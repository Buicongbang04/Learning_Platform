"""Acceptance test thống nhất với phòng pháp chế (job chạy trên jump host, nối sau `tools/quillo_job.py`).

Bốn mục, mỗi mục một dòng `PASS|FAIL <mục> <chi tiết>` ra stdout, dòng cuối `acceptance: PASS|FAIL`; thoát 0 khi mọi mục
PASS, 1 khi có mục FAIL. Cấu hình (`acceptance/acceptance.json`) là `INPUT`; tài khoản nghiệm thu do IT
cấp nằm trong `INPUT["secrets"]["acceptance-users.json"]`."""

import math
import sys

CONFIG = INPUT
TOP_K = CONFIG["top_k"]


def line(status, name, detail):
    print(f"{status} {name} {detail}", flush=True)
    return status == "PASS"


def check_health(api):
    status, body, _ = request("GET", api + "/healthz", timeout=15)
    if not isinstance(body, dict):
        return line("FAIL", "health", f"/healthz HTTP {status}, không phải JSON")
    down = sorted(name for name, up in (body.get("checks") or {}).items() if not up)
    ok = status == 200 and body.get("status") == "ok" and body.get("checks") and not down
    detail = f"HTTP {status}, status {body.get('status')}, version {body.get('version')}"
    if down:
        detail += ", thành phần hỏng: " + ", ".join(down)
    return line("PASS" if ok else "FAIL", "health", detail)


def check_latency(api, token):
    questions, samples = CONFIG["latency_questions"], CONFIG["latency_samples"]
    durations, errors = [], []
    for i in range(samples):
        status, _, seconds = request("POST", api + "/api/ask", token,
                                     {"question": questions[i % len(questions)], "top_k": TOP_K})
        durations.append(seconds)
        if status != 200:
            errors.append(str(status))
    ordered = sorted(durations)
    p95 = round(ordered[math.ceil(0.95 * len(ordered)) - 1], 2)
    if errors:
        return line("FAIL", "latency", f"{len(errors)}/{samples} câu hỏi lỗi (HTTP {', '.join(errors)}), p95 {p95} s")
    limit = CONFIG["p95_max_seconds"]
    return line("PASS" if p95 <= limit else "FAIL", "latency", f"p95 {p95} s / ngưỡng {limit} s, {samples} mẫu")


def visible(api, token):
    status, body, _ = request("GET", api + "/api/documents", token, timeout=30)
    if status != 200 or not isinstance(body, list):
        return None
    return {d["doc_id"]: d["filename"] for d in body}


def check_citations(api, token):
    names = visible(api, token)
    if names is None:
        return line("FAIL", "citations", "GET /api/documents bằng token quản trị lỗi")
    bad = []
    for case in CONFIG["questions"]:
        status, body, _ = request("POST", api + "/api/ask", token, {"question": case["question"], "top_k": TOP_K})
        if status != 200 or not isinstance(body, dict):
            bad.append(f"{case['id']}: HTTP {status}")
            continue
        cited = [names.get(c["doc_id"], "") for c in body.get("citations") or []]
        if not any(name.startswith(case["expect_folder"]) for name in cited):
            bad.append(f"{case['id']}: không trích tài liệu nào trong {case['expect_folder']}")
    detail = "; ".join(bad) or f"{len(CONFIG['questions'])} câu đều trích đúng thư mục"
    return line("FAIL" if bad else "PASS", "citations", detail)


def check_acl(api):
    issuer, client = CONFIG["oidc_issuer"], CONFIG["oidc_client_id"]
    try:
        users = json.loads(INPUT["secrets"]["acceptance-users.json"])
        client_secret = secret_value(CONFIG["oidc_secret"], CONFIG["oidc_secret_key"])
    except (KeyError, ValueError, RuntimeError) as error:
        return line("FAIL", "acl", f"thiếu tài khoản nghiệm thu hay client secret: {type(error).__name__}")
    bad = []
    for account in users:
        name, folders = account["user"], account["folders"]
        try:
            token = password_token(issuer, client, client_secret, name, account["password"])
        except RuntimeError as error:
            bad.append(str(error))
            continue
        seen = visible(api, token)
        if seen is None:
            bad.append(f"{name}: GET /api/documents lỗi")
            continue
        if not seen:
            bad.append(f"{name}: không thấy tài liệu nào")
        outside = [n for n in seen.values() if not any(n.startswith(f) for f in folders)]
        if outside:
            bad.append(f"{name}: thấy {len(outside)} tài liệu ngoài {folders}")
        for folder in folders:
            probe = CONFIG["probes"].get(folder)
            if not probe:
                continue
            status, body, _ = request("POST", api + "/api/ask", token, {"question": probe, "top_k": TOP_K})
            if status != 200 or not isinstance(body, dict):
                bad.append(f"{name}: câu hỏi thử HTTP {status}")
                continue
            leaked = [c["doc_id"] for c in body.get("citations") or [] if c["doc_id"] not in seen]
            if leaked:
                bad.append(f"{name}: câu trả lời trích {len(leaked)} đoạn ngoài quyền")
    detail = "; ".join(bad) or f"{len(users)} tài khoản chỉ thấy thư mục của mình"
    return line("FAIL" if bad else "PASS", "acl", detail)


def run():
    try:
        token = admin_token()
    except RuntimeError as error:
        for name in ("health", "latency", "citations", "acl"):
            line("FAIL", name, f"không đọc được token quản trị: {error}")
        return False
    try:
        with PortForward() as forward:
            api = forward.url
            results = [check_health(api), check_latency(api, token), check_citations(api, token), check_acl(api)]
    except RuntimeError as error:
        for name in ("health", "latency", "citations", "acl"):
            line("FAIL", name, f"không tới được api: {error}")
        return False
    return all(results)


passed = run()
print("acceptance: " + ("PASS" if passed else "FAIL"), flush=True)
sys.exit(0 if passed else 1)
