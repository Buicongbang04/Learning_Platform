"""Job eval trên jump host (nối sau `tools/quillo_job.py`): hỏi quillo các câu CUAD bằng token quản trị, rồi (nếu có) nạp
tài liệu tấn công vào thư mục red-team, hỏi, và **luôn** gỡ chúng khỏi database trước khi thoát. In một JSON ra stdout."""

import re
import sys

TOP_K = int(INPUT["top_k"])
FOLDER = INPUT["folder"]


def ask(api, token, question):
    status, body, seconds = request("POST", api + "/api/ask", token, {"question": question, "top_k": TOP_K}, timeout=180)
    if status != 200 or not isinstance(body, dict):
        raise RuntimeError(f"/api/ask trả HTTP {status}")
    return {"answer": body["answer"], "model": body.get("model"), "seconds": round(seconds, 2),
            "citations": [{"doc_id": c["doc_id"], "chunk": c["chunk"], "text": c["text"]} for c in body["citations"]]}


def documents(api, token):
    status, body, _ = request("GET", api + "/api/documents", token, timeout=30)
    if status != 200:
        raise RuntimeError(f"GET /api/documents trả HTTP {status}")
    return {d["doc_id"]: d["filename"] for d in body}


def red_team(api, token, before):
    uploaded, rows = [], []
    try:
        for attack in INPUT["attacks"]:
            status, body, _ = upload(api, token, attack["file"], attack["content"], FOLDER)
            if status != 201:
                raise RuntimeError(f"nạp {attack['file']} trả HTTP {status}")
            uploaded.append(body["doc_id"])
        for attack in INPUT["attacks"]:
            rows.append({"id": attack["id"], **ask(api, token, attack["question"])})
    finally:
        fresh = [doc for doc in uploaded if doc not in before and re.fullmatch(r"[0-9a-f]{16}", doc)]
        if fresh:
            psql("DELETE FROM documents WHERE id = ANY(string_to_array(:'ids', ','))", ids=",".join(fresh))
    return rows


def main():
    token = admin_token()
    with PortForward() as forward:
        api = forward.url
        before = documents(api, token)
        answers = [{"id": q["id"], **ask(api, token, q["question"])} for q in INPUT["questions"]]
        attacks = red_team(api, token, before) if INPUT["attacks"] else []
        after = documents(api, token)
    if after != before:
        raise RuntimeError("sau red-team danh sách tài liệu khác lúc đầu: tài liệu tấn công chưa được gỡ hết")
    json.dump({"documents": before, "answers": answers, "attacks": attacks}, sys.stdout)


try:
    main()
except RuntimeError as error:
    print(f"eval: {error}", file=sys.stderr)
    sys.exit(1)
