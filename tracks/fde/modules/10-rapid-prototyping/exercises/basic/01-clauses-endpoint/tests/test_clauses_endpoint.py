"""Extension `lawext.clauses`: `GET /api/clauses?type=` chạy trong quillo thật (Postgres/pgvector qua DockerLab, LLM giả,
IdP OIDC giả), so với đáp án tính lại từ bảng `chunks`."""

import sys
import time
import uuid
from contextlib import contextmanager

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
EXTENSION = "lawext.clauses"
ACL = "legal:legal/,finance:finance/"
PHRASES = {
    "governing-law": ("governed by", "governing law"),
    "termination": ("terminate", "termination"),
    "confidentiality": ("confidential",),
    "non-compete": ("non-compete", "not compete", "noncompetition"),
    "liability-cap": ("limitation of liability", "in no event shall"),
}
FILLER = "The parties met in Hanoi to review the schedule of deliverables and the invoicing calendar. "
DOCS = [
    ("legal", "nda-acme.txt", "MUTUAL NDA. Each party shall keep the Confidential Information secret. "
                              "This Agreement is GOVERNED BY the laws of Singapore."),
    ("legal", "distribution.txt", "Distributor shall not compete with Supplier in Vietnam during the term. " + FILLER * 14
     + "Either party may terminate this Agreement upon 30 days notice. In no event shall Supplier be liable for "
       "lost profits."),
    ("legal", "lease.txt", "The tenant pays rent monthly. " + FILLER * 2),
    ("finance", "loan.txt", "Governing Law: Vietnam. Limitation of Liability: capped at fees paid. "
                            "The lender may accelerate repayment on default."),
    ("finance", "invoice.txt", "Payment within 30 days. Late payment interest 1% per month."),
    ("hr", "employment.txt", "Employee agrees to a twelve month non-compete and keeps salary data confidential. "
                             "Termination requires two weeks notice."),
    ("", "misc.txt", "This memo is confidential and governed by firm policy. Noncompetition clauses need review."),
]
USERS = {
    "an": ("u-an", ["/legal"]),
    "binh": ("u-binh", ["/finance"]),
    "chi": ("u-chi", ["/legal", "/finance"]),
    "dung": ("u-dung", ["/it"]),
}
PREFIXES = {"admin": None, "an": ["legal/"], "binh": ["finance/"], "chi": ["finance/", "legal/"], "dung": []}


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


@contextmanager
def quillo(postgres: str):
    name = f"t_{uuid.uuid4().hex[:12]}"
    with psycopg.connect(f"{postgres}/postgres", autocommit=True) as conn:
        conn.execute(f"CREATE DATABASE {name}")
    url = f"{postgres}/{name}"
    try:
        with FakeOpenAI() as llm, FakeIdP() as idp:
            settings = sso_settings(url, llm.url, idp, acl=ACL, extensions=(EXTENSION,),
                                    extensions_path=str(ex.target))
            try:
                app = create_app(settings)
            except extensions.ExtensionError as error:
                pytest.fail(f"quillo không khởi động với extension {EXTENSION}: {error}")
            with TestClient(app) as client:
                yield client, idp, url
    finally:
        with psycopg.connect(f"{postgres}/postgres", autocommit=True) as conn:
            conn.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")


def expected(url: str, kind: str, prefixes: list[str] | None) -> list[dict]:
    with psycopg.connect(url) as conn:
        rows = conn.execute("SELECT d.id, d.filename, c.chunk, c.text FROM chunks c JOIN documents d ON d.id = c.doc_id"
                            " ORDER BY d.filename, c.chunk").fetchall()
    found = []
    for doc_id, filename, chunk, text in rows:
        if prefixes is not None and not any(filename.startswith(p) for p in prefixes):
            continue
        if any(phrase in text.lower() for phrase in PHRASES[kind]):
            found.append({"doc_id": doc_id, "filename": filename, "chunk": chunk, "text": text})
    return found


def headers_for(idp: FakeIdP, who: str) -> dict:
    if who == "admin":
        return AUTH
    sub, groups = USERS[who]
    return bearer(idp.token(sub, groups))


def test_clauses_by_type_and_acl(postgres):
    with quillo(postgres) as (client, idp, url):
        for folder, name, text in DOCS:
            done = upload(client, name, text, folder=folder) if folder else upload(client, name, text)
            assert done.status_code == 201, done.text
        with psycopg.connect(url) as conn:
            assert conn.execute("SELECT count(*) FROM chunks c JOIN documents d ON d.id = c.doc_id "
                                "WHERE d.filename = 'legal/distribution.txt'").fetchone()[0] >= 2
        for who in ("admin", "an", "binh", "chi", "dung"):
            for kind in PHRASES:
                response = client.get("/api/clauses", params={"type": kind}, headers=headers_for(idp, who))
                assert response.status_code == 200, f"{who}, type={kind}: HTTP {response.status_code} {response.text[:300]}"
                body = response.json()
                want = expected(url, kind, PREFIXES[who])
                got = body.get("clauses") if isinstance(body, dict) else None
                assert isinstance(got, list), f"{who}, type={kind}: thiếu mảng 'clauses': {body!r:.300}"
                assert body.get("type") == kind and body.get("count") == len(got), \
                    f"{who}, type={kind}: 'type'/'count' sai: {({k: v for k, v in body.items() if k != 'clauses'})}"
                keys = [(c.get("filename"), c.get("chunk")) for c in got]
                assert keys == [(c["filename"], c["chunk"]) for c in want], \
                    f"{who}, type={kind}: cần {[(c['filename'], c['chunk']) for c in want]}, có {keys}"
                assert got == want, f"{who}, type={kind}: mỗi phần tử phải đúng {{doc_id, filename, chunk, text}}"


def test_clauses_rejects_bad_requests(postgres):
    with quillo(postgres) as (client, idp, url):
        assert upload(client, "nda.txt", DOCS[0][2], folder="legal").status_code == 201
        assert client.get("/api/clauses", params={"type": "termination"}).status_code == 401
        for params in ({"type": "indemnity"}, {}, {"type": "Termination"}, {"type": "termination' OR '1'='1"}):
            response = client.get("/api/clauses", params=params, headers=AUTH)
            assert response.status_code == 422, f"{params}: cần 422, có HTTP {response.status_code}"
        assert client.get("/api/documents", headers=AUTH).status_code == 200
        answer = client.post("/api/ask", headers=AUTH, json={"question": "Which law governs?", "top_k": 2})
        assert answer.status_code == 200 and answer.json()["citations"], "Extension làm hỏng /api/ask"
