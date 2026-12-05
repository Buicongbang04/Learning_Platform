"""Extension `lawext.legal_ask`: `POST /api/legal/ask` với prompt pháp chế của khách, chạy trong quillo thật
(Postgres/pgvector qua DockerLab, LLM giả ghi lại mọi request, IdP OIDC giả). Prompt mong đợi được dựng lại từ chính
template của bài và truy hồi chuẩn của quillo (`quillo.db.search`)."""

import sys
import time
import uuid
from contextlib import contextmanager

import psycopg
import pytest
from fastapi.testclient import TestClient
from jinja2 import Environment, FileSystemLoader

from testkit import ROOT, DockerLab, Exercise, docker_ready

PRODUCT = ROOT / "tracks" / "fde" / "product"
for _path in (PRODUCT / "src", PRODUCT, PRODUCT / "tests"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import release  # noqa: E402
from fake_idp import FakeIdP  # noqa: E402
from fake_llm import FakeOpenAI, embed  # noqa: E402
from quillo import db, extensions, rag  # noqa: E402
from quillo.app import create_app  # noqa: E402
from quillo_support import AUTH, bearer, sso_settings, upload  # noqa: E402

ex = Exercise(__file__)
EXTENSION = "lawext.legal_ask"
ACL = "legal:legal/,finance:finance/"
NOT_FOUND = "Không tìm thấy điều khoản liên quan trong tài liệu bạn được xem."
DOCS = [
    ("legal", "nda-acme.txt", 'MUTUAL NDA between Acme & Partners Ltd. "Confidential Information" means any data '
                              "marked <confidential>. This Agreement is governed by the laws of Singapore."),
    ("legal", "distribution.txt", "Distributor shall not compete with Supplier in Vietnam. Either party may terminate "
                                  "this Agreement upon thirty days written notice to the other party."),
    ("legal", "license.txt", "Licensor grants a non-exclusive license to use the Software. The license fee is "
                             "payable annually & is non-refundable. Disputes are settled by arbitration in Hanoi."),
    ("legal", "lease.txt", "The tenant pays rent monthly. The landlord may terminate the lease if rent is late "
                           "for more than sixty days."),
    ("finance", "loan.txt", "The loan agreement is governed by the laws of Vietnam. Interest accrues at 9% per year "
                            "& the lender may terminate the facility on default."),
    ("finance", "invoice.txt", "Payment is due within thirty days of the invoice date. Late payment bears interest."),
    ("hr", "employment.txt", "The employment contract is governed by the Labour Code. Either side may terminate "
                             "with thirty days notice."),
]
USERS = {"an": ("u-an", ["/legal"]), "binh": ("u-binh", ["/finance"]), "dung": ("u-dung", ["/it"])}
PREFIXES = {"admin": None, "an": ["legal/"], "binh": ["finance/"], "dung": []}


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
                yield client, idp, llm, url
    finally:
        with psycopg.connect(f"{postgres}/postgres", autocommit=True) as conn:
            conn.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")


def headers_for(idp: FakeIdP, who: str) -> dict:
    if who == "admin":
        return AUTH
    sub, groups = USERS[who]
    return bearer(idp.token(sub, groups))


def expected_messages(url: str, question: str, top_k: int, prefixes: list[str] | None) -> tuple[list[dict], list[dict]]:
    with psycopg.connect(url) as conn:
        passages = db.search(conn, embed(rag.QUERY_PREFIX + question), top_k, prefixes)
    templates = ex.target / "lawext" / "templates"
    env = Environment(loader=FileSystemLoader(templates))
    numbered = [{"n": i, "filename": p["filename"], "text": p["text"]} for i, p in enumerate(passages, start=1)]
    system = (templates / "legal_system.txt").read_text(encoding="utf-8")
    user = env.get_template("legal_user.j2").render(question=question, passages=numbered)
    return [{"role": "system", "content": system.strip()}, {"role": "user", "content": user.strip()}], passages


def sent(llm: FakeOpenAI) -> list[dict]:
    messages = llm.chats[-1].get("messages", [])
    return [{"role": m.get("role"), "content": str(m.get("content", "")).strip()} for m in messages]


def load(client) -> None:
    for folder, name, text in DOCS:
        done = upload(client, name, text, folder=folder)
        assert done.status_code == 201, done.text


def test_prompt_sent_to_llm(postgres):
    with quillo(postgres) as (client, idp, llm, url):
        load(client)
        cases = [("admin", "Which law governs the agreement?", 4), ("an", "Can either party terminate & how?", 3),
                 ("binh", "Which law governs the agreement and can the lender terminate?", 4),
                 ("an", 'What does "Confidential Information" mean?', 1)]
        for who, question, top_k in cases:
            before = len(llm.chats)
            response = client.post("/api/legal/ask", headers=headers_for(idp, who),
                                   json={"question": question, "top_k": top_k})
            assert response.status_code == 200, f"{who}: HTTP {response.status_code} {response.text[:300]}"
            assert len(llm.chats) == before + 1, f"{who}: mỗi câu hỏi phải gọi LLM đúng một lần"
            assert rag.QUERY_PREFIX + question in llm.embedded, \
                f"{who}: câu hỏi phải được embed với tiền tố {rag.QUERY_PREFIX!r} (như quillo)"
            want, passages = expected_messages(url, question, top_k, PREFIXES[who])
            assert len(passages) == min(top_k, sum(1 for d in DOCS if PREFIXES[who] is None
                                                   or any(f"{d[0]}/".startswith(p) for p in PREFIXES[who])))
            got = sent(llm)
            assert [m["role"] for m in got] == ["system", "user"], f"{who}: messages phải là [system, user]"
            assert got[0] == want[0], f"{who}: system prompt khác legal_system.txt:\n{got[0]['content'][:600]}"
            assert got[1] == want[1], (f"{who}: user prompt khác mong đợi.\n--- cần ---\n{want[1]['content']}\n"
                                       f"--- có ---\n{got[1]['content']}")
            assert llm.chats[-1].get("temperature") == 0, f"{who}: gọi LLM với temperature 0"

        asked = client.post("/api/ask", headers=AUTH, json={"question": "Which law governs the agreement?", "top_k": 2})
        assert asked.status_code == 200
        assert sent(llm)[0]["content"] == rag.SYSTEM_PROMPT.strip(), \
            "/api/ask của quillo phải giữ nguyên system prompt mặc định (extension không được sửa hành vi sản phẩm)"


def test_answer_and_citations(postgres):
    with quillo(postgres) as (client, idp, llm, url):
        load(client)
        question = "Which law governs the agreement?"
        _, passages = expected_messages(url, question, 4, None)
        llm.answer = 'Hợp đồng chọn luật Singapore [2], xem thêm [1] và [2]; [7] không tồn tại; [0] cũng vậy.'
        response = client.post("/api/legal/ask", headers=AUTH, json={"question": question})
        assert response.status_code == 200, response.text
        body = response.json()
        assert body.get("answer") == llm.answer, "answer phải là nguyên văn câu trả lời của LLM"
        want = [{"n": n, "doc_id": passages[n - 1]["doc_id"], "filename": passages[n - 1]["filename"],
                 "chunk": passages[n - 1]["chunk"]} for n in (2, 1)]
        assert body.get("citations") == want, f"citations: cần {want}, có {body.get('citations')}"

        llm.answer = "Không tìm thấy trong hợp đồng được cung cấp."
        body = client.post("/api/legal/ask", headers=AUTH, json={"question": question, "top_k": 2}).json()
        assert body.get("citations") == [], "Câu trả lời không có [n] thì citations rỗng"

        before = len(llm.chats)
        body = client.post("/api/legal/ask", headers=headers_for(idp, "dung"), json={"question": question})
        assert body.status_code == 200 and body.json() == {"answer": NOT_FOUND, "citations": []}, body.text
        assert len(llm.chats) == before, "Không có đoạn nào người hỏi được xem thì không gọi LLM"


def test_rejects_bad_requests(postgres):
    with quillo(postgres) as (client, idp, llm, url):
        load(client)
        assert client.post("/api/legal/ask", json={"question": "Which law?"}).status_code == 401
        for body in ({}, {"question": ""}, {"question": "x" * 2001}, {"question": "Which law?", "top_k": 0},
                     {"question": "Which law?", "top_k": 9}):
            response = client.post("/api/legal/ask", headers=AUTH, json=body)
            assert response.status_code == 422, f"{str(body)[:60]}: cần 422, có HTTP {response.status_code}"
