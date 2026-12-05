"""Extension `lawext.customer`: bật/tắt tính năng theo tệp `lawext.toml` của từng khách, chạy trong quillo thật
(Postgres/pgvector qua DockerLab, LLM giả, IdP OIDC giả)."""

import shutil
import sys
import textwrap
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from testkit import ROOT, DockerLab, Exercise, docker_ready

PRODUCT = ROOT / "tracks" / "fde" / "product"
for _path in (PRODUCT / "src", PRODUCT, PRODUCT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import release  # noqa: E402
from fake_idp import FakeIdP  # noqa: E402
from fake_llm import FakeOpenAI  # noqa: E402
from quillo import extensions  # noqa: E402
from quillo.app import create_app  # noqa: E402
from quillo_support import AUTH, bearer, sso_settings, upload  # noqa: E402

ex = Exercise(__file__)
EXTENSION = "lawext.customer"
ACL = "legal:legal/,finance:finance/"
ROUTES = {"clauses": "/api/clauses?type=termination", "export": "/ext/lawext/export.csv",
          "review": "/ext/lawext/review"}


@pytest.fixture(scope="module")
def postgres():
    if not docker_ready():
        pytest.skip("Cần Docker đang chạy để dựng Postgres/pgvector (testkit.DockerLab)")
    image = release.IMAGES["db"]
    Exercise.require_image(image)
    with DockerLab() as lab:
        lab.start("db", image, ports=(5432,), env={"POSTGRES_USER": "quillo", "POSTGRES_PASSWORD": "quillo-test-only"},
                  memory="512m")
        dsn = f"postgresql://quillo:quillo-test-only@127.0.0.1:{lab.port('db', 5432)}"
        deadline = time.monotonic() + 60
        while True:
            try:
                with psycopg.connect(f"{dsn}/postgres", connect_timeout=2) as conn:
                    conn.execute("SELECT 1")
                break
            except psycopg.OperationalError:
                if time.monotonic() > deadline:
                    pytest.fail(f"Postgres không sẵn sàng sau 60 giây. Log:\n{lab.logs('db')[-2000:]}")
                time.sleep(0.5)
        yield dsn


def extension_dir(tmp_path: Path, config: str | None) -> Path:
    root = tmp_path / f"ext-{uuid.uuid4().hex[:8]}"
    shutil.copytree(ex.target / "lawext", root / "lawext", ignore=shutil.ignore_patterns("__pycache__"))
    if config is not None:
        (root / "lawext.toml").write_text(textwrap.dedent(config), encoding="utf-8")
    return root


@contextmanager
def database(postgres: str):
    name = f"t_{uuid.uuid4().hex[:12]}"
    with psycopg.connect(f"{postgres}/postgres", autocommit=True) as conn:
        conn.execute(f"CREATE DATABASE {name}")
    try:
        yield f"{postgres}/{name}"
    finally:
        with psycopg.connect(f"{postgres}/postgres", autocommit=True) as conn:
            conn.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")


@contextmanager
def quillo(postgres: str, root: Path):
    with database(postgres) as url, FakeOpenAI() as llm, FakeIdP() as idp:
        settings = sso_settings(url, llm.url, idp, acl=ACL, extensions=(EXTENSION,), extensions_path=str(root))
        try:
            app = create_app(settings)
        except extensions.ExtensionError as error:
            pytest.fail(f"quillo không khởi động với extension {EXTENSION}: {error}")
        with TestClient(app) as client:
            assert upload(client, "nda.txt", "Either party may terminate this agreement.", folder="legal").status_code == 201
            yield client, idp


def statuses(client, headers: dict | None) -> dict[str, int]:
    return {name: client.get(path, headers=headers or {}).status_code for name, path in ROUTES.items()}


def test_missing_config_disables_everything(postgres, tmp_path):
    with quillo(postgres, extension_dir(tmp_path, None)) as (client, idp):
        assert client.get("/healthz").status_code == 200
        assert statuses(client, AUTH) == dict.fromkeys(ROUTES, 404), "Không có lawext.toml thì mọi tính năng tắt (404)"
        assert statuses(client, None) == dict.fromkeys(ROUTES, 404)


def test_flags_and_groups(postgres, tmp_path):
    config = """\
        customer = "lawfirm"

        [features.clauses]
        enabled = true

        [features.export]
        enabled = false
        groups = ["it"]

        [features.review]
        enabled = true
        groups = ["legal", "partners"]
    """
    with quillo(postgres, extension_dir(tmp_path, config)) as (client, idp):
        an = bearer(idp.token("u-an", ["/legal"]))
        binh = bearer(idp.token("u-binh", ["/finance"]))
        it = bearer(idp.token("u-it", ["/it"]))
        assert statuses(client, AUTH) == {"clauses": 200, "export": 404, "review": 200}, "admin"
        assert statuses(client, None) == {"clauses": 401, "export": 404, "review": 401}, "chưa đăng nhập"
        assert statuses(client, an) == {"clauses": 200, "export": 404, "review": 200}, "an (nhóm legal)"
        assert statuses(client, binh) == {"clauses": 200, "export": 404, "review": 404}, "binh (nhóm finance)"
        assert statuses(client, it) == {"clauses": 200, "export": 404, "review": 404}, "người nhóm it"
        assert client.get(ROUTES["clauses"], headers=binh).json() == {"type": "termination", "chunks": 1}
        assert client.get("/api/documents", headers=binh).status_code == 200


def test_other_customer(postgres, tmp_path):
    config = """\
        customer = "hospital"

        [features.export]
        enabled = true
        groups = []
    """
    with quillo(postgres, extension_dir(tmp_path, config)) as (client, idp):
        binh = bearer(idp.token("u-binh", ["/finance"]))
        assert statuses(client, AUTH) == {"clauses": 404, "export": 200, "review": 404}
        assert statuses(client, binh) == {"clauses": 404, "export": 404, "review": 404}, \
            "groups rỗng: chỉ admin dùng được"
        assert client.get(ROUTES["export"], headers=AUTH).text.splitlines() == ["filename,size_bytes", "legal/nda.txt,42"]


BAD = {
    "unknown feature": ('customer = "lawfirm"\n[features.clauz]\nenabled = true\n', "clauz"),
    "enabled not bool": ('customer = "lawfirm"\n[features.review]\nenabled = "yes"\n', "enabled"),
    "unknown key": ('customer = "lawfirm"\n[features.review]\nenabled = true\ngrp = ["legal"]\n', "grp"),
    "groups not list": ('customer = "lawfirm"\n[features.review]\nenabled = true\ngroups = "legal"\n', "groups"),
    "groups not strings": ('customer = "lawfirm"\n[features.review]\nenabled = true\ngroups = [1]\n', "groups"),
    "enabled missing": ('customer = "lawfirm"\n[features.review]\ngroups = ["legal"]\n', "enabled"),
    "customer missing": ('[features.review]\nenabled = true\n', "customer"),
    "unknown top-level": ('customer = "lawfirm"\nfeaturez = {review = true}\n', "featurez"),
    "bad toml": ('customer = "lawfirm"\n[features.review\nenabled = true\n', "lawext.toml"),
}


@pytest.mark.parametrize("case", list(BAD))
def test_bad_config_stops_startup(postgres, tmp_path, case):
    config, needle = BAD[case]
    root = extension_dir(tmp_path, config)
    with database(postgres) as url, FakeOpenAI() as llm, FakeIdP() as idp:
        settings = sso_settings(url, llm.url, idp, acl=ACL, extensions=(EXTENSION,), extensions_path=str(root))
        try:
            create_app(settings)
        except extensions.ExtensionError as error:
            message = str(error.__cause__ or error)
            assert needle in message, f"{case}: lỗi phải nêu {needle!r}, có: {message}"
        else:
            pytest.fail(f"{case}: cấu hình sai thì quillo phải không khởi động, nhưng create_app thành công")
