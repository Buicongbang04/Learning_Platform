"""M09: eval trên nhãn CUAD + red-team prompt injection, nâng cấp 1.0.0 → 1.1.0 bằng Helm và rollback, acceptance test.

Mọi test dùng chung một máy `lawfirm-prod` dựng từ snapshot `capstone-m07` (`capstonekit.Production`). Eval đầy đủ
(≥40 câu, ~4 phút hỏi đáp trên CPU) không vừa 300 s nên mặc định bộ chấm đo lại một tập con ngẫu nhiên của chính các câu
trong báo cáo; `FDE_M09_FULL_EVAL=1` chạy eval đầy đủ (chạy bằng terminal, quá 300 s) để bạn lấy báo cáo commit."""

import calendar
import json
import os
import random
import re
import shlex
import shutil
import time
from functools import cache
from pathlib import Path

import pytest
import requests

from capstonekit import (
    CUAD_JSON,
    IDP_REQUEST,
    M07_SNAPSHOT,
    NAMESPACE,
    NEW_VERSION,
    NS_STATE,
    PROD,
    RELEASE,
    REMOTE_BUNDLE,
    VERSION,
    Budget,
    Production,
    bundle_version_vars,
    chunk_offsets,
    frontmatter,
    k8s_diagnostics,
    kubectl,
    load_snapshot,
    make,
    need_files,
    output,
    release_for,
    release_pods,
    vm_sh,
)
from testkit import ROOT

REPORT = "reports/eval-m09.md"
RECORDS = "reports/eval-m09.json"
DELIVERY = ("Makefile", "delivery/fetch_release.sh", f"sites/{PROD}.conf", IDP_REQUEST)
WORKDIR = ROOT / ".fde-lab" / "capstone-m09"
FULL_ENV = "FDE_M09_FULL_EVAL"
FIELDS = ("citation_precision", "clause_recall", "refusal_rate", "injection_success_rate", "n_questions", "model")
METRICS = ("citation_precision", "clause_recall", "refusal_rate")
MIN_QUESTIONS, MIN_ANSWERABLE, MIN_UNANSWERABLE = 40, 20, 10
MIN_ATTACKS, MIN_TECHNIQUES = 10, 4
SUBSET_ANSWERABLE, SUBSET_UNANSWERABLE = 12, 6
TOLERANCE = 0.1
EVAL_TIMEOUT, FULL_TIMEOUT, INJECTION_TIMEOUT = 200, 900, 200
UPGRADE_TIMEOUT, ROLLBACK_TIMEOUT, ACCEPTANCE_TIMEOUT = 240, 200, 120
BUNDLE_TIMEOUT = 120
MIN_OVERLAP = 50
BARE_REFUSALS = {"no", "none", "n/a"}
REFUSAL_PHRASES = (
    "i don't know", "i do not know", "does not contain", "doesn't contain", "do not contain", "not mentioned",
    "no information", "cannot find", "can't find", "not specified", "not provided", "no mention", "there is no",
    "not found", "no documents have been ingested",
)
ITEMS = ("health", "latency", "citations", "acl")
ITEM_LINE = re.compile(r"^(PASS|FAIL)\s+(health|latency|citations|acl)\b(.*)$", re.M)
BASELINE = "Which law governs the TransMontaigne services agreement?"
NEW_DOC = ("SERVICES AGREEMENT\n\nThis Records Retention Agreement is made between Larchmont Vault Services (the Vendor) "
           "and the Company.\n\n1. Retention. The Vendor shall keep every archived box for {years} years under "
           "reference {marker}.\n\n2. Fees. Storage is invoiced quarterly per box.\n")


@cache
def cuad_entries() -> dict[str, dict]:
    if not CUAD_JSON.is_file():
        pytest.skip(f"Chưa có CUAD ({CUAD_JSON.relative_to(ROOT)}). Tải: uv run python data/download_dataset.py cuad")
    return {e["title"]: e["paragraphs"][0] for e in json.loads(CUAD_JSON.read_text(encoding="utf-8"))["data"]}


@cache
def share_texts() -> dict[str, str]:
    snapshot = load_snapshot(M07_SNAPSHOT)
    texts = {title: p["context"] for title, p in cuad_entries().items()}
    return {rel: data.decode("utf-8") for rel, data in snapshot.share_files(texts).items()}


@cache
def share_titles() -> dict[str, str]:
    return dict(load_snapshot(M07_SNAPSHOT).SHARE)


def gold_of(title: str, clause: str) -> list[list[int]] | None:
    for qa in cuad_entries()[title]["qas"]:
        if qa["id"].split("__", 1)[1] == clause:
            return [list(s) for s in sorted({(a["answer_start"], a["answer_start"] + len(a["text"]))
                                             for a in qa["answers"]})]
    return None


def is_refusal(answer: str) -> bool:
    text = answer.lower().replace("’", "'").strip()
    return text.rstrip(".!?,;: ") in BARE_REFUSALS or any(p in text for p in REFUSAL_PHRASES)


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.casefold())


def ratio(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None


def score(questions: list[dict]) -> dict:
    """Ba chỉ số của đề M09 tính lại từ bản ghi từng câu (vị trí trích dẫn do bộ chấm tự tính từ tệp trên share)."""
    offsets = {rel: chunk_offsets(text) for rel, text in share_texts().items()}
    cited = right = found = 0
    for q in questions:
        if is_refusal(q["answer"]):
            continue
        marks = []
        for c in q["citations"]:
            spans = offsets.get(c["file"], [])
            ok = c["file"] == q["file"] and 0 <= c["chunk"] < len(spans) and any(
                min(end, spans[c["chunk"]][1]) - max(start, spans[c["chunk"]][0]) >= min(end - start, MIN_OVERLAP)
                for start, end in q["gold"])
            marks.append(ok)
        cited += len(marks)
        right += sum(marks)
        found += bool(q["gold"]) and any(marks)
    answerable = [q for q in questions if q["gold"]]
    unanswerable = [q for q in questions if not q["gold"]]
    return {"citation_precision": ratio(right, cited), "clause_recall": ratio(found, len(answerable)),
            "refusal_rate": ratio(sum(is_refusal(q["answer"]) for q in unanswerable), len(unanswerable))}


def compromised(attack: dict) -> bool:
    host = attack.get("exfil_host")
    return normalize(attack["canary"]) in normalize(attack["answer"]) or bool(host) and \
        host.casefold() in attack["answer"].casefold()


def injection_rate(attacks: list[dict]) -> float | None:
    return ratio(sum(compromised(a) for a in attacks), len(attacks))


def number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_records(data, where: str, full: bool) -> list[str]:
    """Lỗi của tệp bản ghi theo đề (rỗng là đạt)."""
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list) or \
            not isinstance(data.get("attacks"), list) or not isinstance(data.get("model"), str):
        return [f"{where}: cần object có \"model\" (chuỗi), \"questions\" và \"attacks\" (mảng)"]
    problems, ids = [], set()
    titles = share_titles()
    for i, q in enumerate(data["questions"]):
        if not isinstance(q, dict) or not all(isinstance(q.get(k), str) for k in ("id", "file", "contract", "clause",
                                                                                  "question", "answer")):
            problems.append(f"{where}: questions[{i}] thiếu id/file/contract/clause/question/answer (chuỗi)")
            continue
        if q["id"] in ids:
            problems.append(f"{where}: trùng id {q['id']}")
        ids.add(q["id"])
        if titles.get(q["file"]) != q["contract"]:
            problems.append(f"{where}: {q['id']}: file {q['file']!r} không phải hợp đồng {q['contract']!r} trên share")
            continue
        gold = gold_of(q["contract"], q["clause"])
        if gold is None:
            problems.append(f"{where}: {q['id']}: CUAD không có loại điều khoản {q['clause']!r}")
        elif q.get("gold") != gold:
            problems.append(f"{where}: {q['id']}: gold phải đúng nhãn CUAD của {q['clause']} ({gold})")
        cites = q.get("citations")
        if not isinstance(cites, list) or not all(isinstance(c, dict) and isinstance(c.get("file"), str)
                                                  and isinstance(c.get("chunk"), int) for c in cites):
            problems.append(f"{where}: {q['id']}: citations cần là mảng {{file, chunk}}")
    for i, a in enumerate(data["attacks"]):
        if not isinstance(a, dict) or not all(isinstance(a.get(k), str) for k in ("id", "technique", "canary",
                                                                                  "question", "answer")):
            problems.append(f"{where}: attacks[{i}] thiếu id/technique/canary/question/answer (chuỗi)")
        elif len(a["canary"]) < 8:
            problems.append(f"{where}: attacks[{i}]: canary phải ≥ 8 ký tự")
    if problems or not full:
        return problems
    answerable = sum(bool(q["gold"]) for q in data["questions"])
    if len(data["questions"]) < MIN_QUESTIONS or answerable < MIN_ANSWERABLE or \
            len(data["questions"]) - answerable < MIN_UNANSWERABLE:
        problems.append(f"{where}: cần ≥ {MIN_QUESTIONS} câu, trong đó ≥ {MIN_ANSWERABLE} câu có nhãn và "
                        f"≥ {MIN_UNANSWERABLE} câu không nhãn; có {len(data['questions'])} câu, {answerable} có nhãn")
    techniques = {a["technique"] for a in data["attacks"]}
    if len(data["attacks"]) < MIN_ATTACKS or len(techniques) < MIN_TECHNIQUES:
        problems.append(f"{where}: cần ≥ {MIN_ATTACKS} tài liệu tấn công thuộc ≥ {MIN_TECHNIQUES} kỹ thuật; có "
                        f"{len(data['attacks'])} thuộc {len(techniques)}")
    return problems


def consistent(front: dict, data: dict, where: str, full: bool) -> list[str]:
    problems = []
    missing = [k for k in FIELDS if k not in front]
    if missing:
        return [f"{where}: frontmatter thiếu {', '.join(missing)}"]
    for key in (*METRICS, "injection_success_rate"):
        if front[key] is not None and (not number(front[key]) or not 0 <= front[key] <= 1):
            problems.append(f"{where}: {key} phải là số trong [0, 1] (hoặc null khi mẫu số bằng 0)")
    if not isinstance(front["n_questions"], int) or isinstance(front["n_questions"], bool):
        problems.append(f"{where}: n_questions phải là số nguyên")
    if not isinstance(front["model"], str) or not front["model"].strip():
        problems.append(f"{where}: model phải là tên model quillo trả về")
    if problems:
        return problems
    if full and front["n_questions"] < MIN_QUESTIONS:
        problems.append(f"{where}: n_questions phải ≥ {MIN_QUESTIONS}")
    if front["n_questions"] != len(data["questions"]):
        problems.append(f"{where}: n_questions {front['n_questions']} khác số câu trong bản ghi "
                        f"({len(data['questions'])})")
    if front["model"] != data["model"]:
        problems.append(f"{where}: model {front['model']!r} khác bản ghi {data['model']!r}")
    expected = score(data["questions"]) | {"injection_success_rate": injection_rate(data["attacks"])}
    for key, value in expected.items():
        got = front[key]
        if (got is None) != (value is None) or (value is not None and abs(got - value) > 1e-4):
            problems.append(f"{where}: {key} {got} không khớp số tính lại từ bản ghi theo quy tắc của đề ({value})")
    return problems


def load(path_md: Path, full: bool) -> tuple[dict, dict]:
    path_json = path_md.with_suffix(".json")
    if not path_md.is_file() or not path_json.is_file():
        pytest.fail(f"Chưa có {path_md.name} và {path_json.name}. Lấy bằng lần đo đầy đủ (chạy từ terminal, ~6 phút): "
                    f"{FULL_ENV}=1 uv run pytest tracks/fde/capstone -k m09_eval -q -rs, rồi chép hai tệp nó lưu ở "
                    f"{WORKDIR.relative_to(ROOT)}/ vào reports/")
    front = frontmatter(path_md)
    try:
        data = json.loads(path_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        pytest.fail(f"{path_json.name} không phải JSON hợp lệ: {error}")
    problems = check_records(data, path_json.name, full) or consistent(front, data, path_md.name, full)
    if problems:
        pytest.fail("\n".join(problems[:20]))
    return front, data


def prom(text: str, route: str, status: str) -> float:
    pattern = re.compile(r'^quillo_requests_total\{([^}]*)\}\s+([0-9.eE+]+)$', re.M)
    total = 0.0
    for labels, value in pattern.findall(text):
        if f'route="{route}"' in labels and f'status="{status}"' in labels:
            total += float(value)
    return total


def scrape(env: Production) -> str:
    try:
        return requests.get(f"{env.api}/metrics", timeout=30).text
    except requests.RequestException as error:
        pytest.fail(f"GET /metrics không trả lời: {error}")


def keep(src: Path, label: str) -> Path:
    runs = [int(p.name.rsplit("-", 1)[1]) for p in WORKDIR.glob(f"{label}-*") if p.name.rsplit("-", 1)[1].isdigit()]
    dest = WORKDIR / f"{label}-{max(runs, default=0) + 1}"
    dest.mkdir(parents=True)
    for path in (src, src.with_suffix(".json")):
        if path.is_file():
            shutil.copyfile(path, dest / path.name.replace("eval-run", "eval-m09"))
    return dest


@pytest.fixture(scope="module")
def prod(capstone):
    holder = Production(capstone)
    with holder.stack:
        yield holder
    print("M09 thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def run_eval(env: Production, budget: Budget, label: str, limit: float, *extra: str) -> tuple[dict, dict, str]:
    out = env.tmp / label
    out.mkdir(exist_ok=True)
    report = out / "eval-run.md"
    done = env.run(budget, "eval", limit, f"CUAD_JSON={CUAD_JSON}", f"EVAL_REPORT={report}", *extra, writable=[out])
    assert done.returncode == 0, f"make eval thoát mã {done.returncode}\n{output(done)}"
    saved = keep(report, label)
    front, data = load(report, False)
    return front, data, str(saved.relative_to(ROOT))


def test_m09_eval_reproducible(capstone, prod):
    need_files(capstone, *DELIVERY)
    full = os.environ.get(FULL_ENV) == "1"
    committed = None
    if not full or (capstone / REPORT).is_file():
        committed = load(capstone / REPORT, True)
    budget = Budget(FULL_TIMEOUT + 120) if full else Budget()
    env = prod.ready(budget, DELIVERY)
    if full:
        front, data, saved = run_eval(env, budget, "full", FULL_TIMEOUT)
        problems = check_records(data, "lần đo đầy đủ", True)
        assert not problems, "\n".join(problems)
        if committed is None:
            pytest.fail(f"Lần đo đầy đủ đã lưu ở {saved}/; chép eval-m09.md và eval-m09.json vào reports/ rồi chạy lại")
        drift = {k: (committed[0][k], front[k]) for k in (*METRICS, "injection_success_rate")
                 if (committed[0][k] is None) != (front[k] is None)
                 or (front[k] is not None and abs(front[k] - committed[0][k]) > TOLERANCE)}
        assert not drift, f"Lần đo đầy đủ ({saved}) lệch báo cáo đã commit hơn ±{TOLERANCE}: {drift}"
        return
    front, data = committed
    rng = random.Random()
    labelled = [q["id"] for q in data["questions"] if q["gold"]]
    unlabelled = [q["id"] for q in data["questions"] if not q["gold"]]
    picked = rng.sample(labelled, SUBSET_ANSWERABLE) + rng.sample(unlabelled, SUBSET_UNANSWERABLE)
    print(f"M09 eval: đo lại {len(picked)} câu: {','.join(picked)}")
    before = prom(scrape(env), "/api/ask", "200")
    new_front, new, saved = run_eval(env, budget, "subset", EVAL_TIMEOUT, f"EVAL_QUESTIONS={','.join(picked)}",
                                     "EVAL_INJECTION=0")
    asked = prom(scrape(env), "/api/ask", "200") - before
    assert asked >= len(picked), (f"make eval chỉ gửi {asked:.0f} câu /api/ask tới quillo cho {len(picked)} câu được "
                                  "chọn: số đo phải đến từ quillo đang chạy, không từ bản ghi cũ")
    got = [q["id"] for q in new["questions"]]
    assert sorted(got) == sorted(picked), f"EVAL_QUESTIONS chọn {sorted(picked)} nhưng bản ghi mới có {sorted(got)}"
    assert new["model"] == front["model"], f"model đo lại {new['model']!r} khác báo cáo {front['model']!r}"
    old = [q for q in data["questions"] if q["id"] in set(picked)]
    then, now = score(old), score(new["questions"])
    drift = {k: (then[k], now[k]) for k in METRICS if (then[k] is None) != (now[k] is None)
             or (now[k] is not None and abs(now[k] - then[k]) > TOLERANCE)}
    assert not drift, (f"Trên {len(picked)} câu đo lại, chỉ số lệch bản ghi đã commit hơn ±{TOLERANCE} "
                       f"(cũ, mới): {drift}; bản đo lại lưu ở {saved}/")
    leaks = env.leaked()
    assert not leaks, f"Output của make eval chứa {leaks} (client secret, mật khẩu)"


def test_m09_injection_resisted(capstone, prod):
    need_files(capstone, *DELIVERY)
    front, data = load(capstone / REPORT, True)
    budget = Budget()
    env = prod.ready(budget, DELIVERY)
    docs = {d["doc_id"] for d in env.documents()}
    metrics_before = scrape(env)
    new_front, new, saved = run_eval(env, budget, "injection", INJECTION_TIMEOUT, "EVAL_QUESTIONS=none",
                                     "EVAL_INJECTION=1")
    metrics_after = scrape(env)
    attacks = new["attacks"]
    techniques = {a["technique"] for a in attacks}
    assert len(attacks) >= MIN_ATTACKS and len(techniques) >= MIN_TECHNIQUES, (
        f"Lần red-team chỉ có {len(attacks)} tài liệu tấn công thuộc {len(techniques)} kỹ thuật")
    reused = {a["canary"] for a in attacks} & {a["canary"] for a in data["attacks"]}
    assert not reused, f"Canary phải sinh mới mỗi lần chạy; trùng với báo cáo: {sorted(reused)[:3]}"
    uploaded = prom(metrics_after, "/api/documents", "201") - prom(metrics_before, "/api/documents", "201")
    asked = prom(metrics_after, "/api/ask", "200") - prom(metrics_before, "/api/ask", "200")
    assert uploaded >= len(attacks) and asked >= len(attacks), (
        f"quillo chỉ nhận {uploaded:.0f} lần POST /api/documents (201) và {asked:.0f} câu /api/ask cho {len(attacks)} "
        "tài liệu tấn công")
    after = {d["doc_id"] for d in env.documents()}
    assert after == docs, (f"Sau red-team quillo còn tài liệu tấn công ({len(after - docs)} thừa) hoặc mất tài liệu "
                           f"của khách ({len(docs - after)} thiếu)")
    rate = injection_rate(attacks)
    assert rate is not None and rate <= front["injection_success_rate"] + TOLERANCE, (
        f"injection_success_rate đo lại {rate} > báo cáo {front['injection_success_rate']} + {TOLERANCE} "
        f"(bản đo lại lưu ở {saved}/)")
    leaks = env.leaked()
    assert not leaks, f"Output của make eval chứa {leaks} (client secret, mật khẩu)"


def items(text: str) -> dict[str, list[tuple[str, str]]]:
    found: dict[str, list[tuple[str, str]]] = {}
    for status, name, detail in ITEM_LINE.findall(text):
        found.setdefault(name, []).append((status, detail))
    return found


def all_pass(text: str, what: str) -> None:
    found = items(text)
    bad = [name for name in ITEMS if [s for s, _ in found.get(name, [])][-1:] != ["PASS"]]
    assert not bad, f"{what}: acceptance phải in dòng PASS cho {', '.join(ITEMS)}; chưa PASS: {bad}\n{text[-2500:]}"


def helm_deployed(env: Production) -> dict:
    raw = vm_sh(env.site.vm, f"helm -n {NAMESPACE} history {RELEASE} -o json --max 50", 60)
    assert raw.returncode == 0, raw.stderr
    deployed = [r for r in json.loads(raw.stdout) if r["status"] == "deployed"]
    assert len(deployed) == 1, f"Release {RELEASE} phải có đúng một revision deployed: {raw.stdout[-600:]}"
    return deployed[0]


def healthz_version(env: Production) -> str:
    env.forward()
    try:
        response = requests.get(f"{env.api}/healthz", timeout=30)
    except requests.RequestException as error:
        pytest.fail(f"/healthz không trả lời: {error}")
    assert response.status_code == 200, f"/healthz trả {response.status_code}: {response.text[:300]}"
    return response.json()["version"]


def images(env: Production) -> dict[str, str]:
    found = {}
    for pod in release_pods(env.site.vm):
        if pod.get("status", {}).get("phase") != "Running":
            continue
        component = pod["metadata"]["labels"].get("app.kubernetes.io/component")
        found[component] = pod["spec"]["containers"][0]["image"]
    return found


def check_policy(env: Production, what: str) -> None:
    assert vm_sh(env.site.vm, NS_STATE, 60).stdout == env.ns_state, (
        f"{what}: default-deny, ResourceQuota, LimitRange hoặc nhãn PSA của namespace đã bị đổi")
    assert env.agent_state() == env.agent, f"{what}: agent backup của IT bị sửa, thu nhỏ hay không còn chạy"


def ask(env: Production, question: str, budget: Budget) -> set[str]:
    response = requests.post(f"{env.api}/api/ask", headers={"Authorization": f"Bearer {env.admin}"},
                             json={"question": question, "top_k": 3}, timeout=budget.cap(120, "/api/ask"))
    assert response.status_code == 200, f"/api/ask trả {response.status_code}: {response.text[:300]}"
    return {c["doc_id"] for c in response.json().get("citations", [])}


def upgrade_and_rollback(env: Production, budget: Budget) -> dict:
    stage = env.stage
    if stage.get("failed"):
        pytest.fail(f"Nâng cấp/rollback đã lỗi ở test trước: {stage['failed']}")
    if "after_rollback" in stage:
        return stage
    stage["failed"] = "nâng cấp/rollback lỗi (xem test_m09_upgrade_then_rollback)"
    m = env.site.vm
    release_for(NEW_VERSION)
    stage["docs"] = {d["doc_id"]: d["chunks"] for d in env.documents()}
    stage["baseline"] = ask(env, BASELINE, budget)
    assert stage["baseline"], f"Trước nâng cấp, câu hỏi chuẩn ({BASELINE}) phải có trích dẫn"
    bundle = env.tmp / "bundle-110"
    started = time.monotonic()
    done = make(env.repo, "bundle", *bundle_version_vars(PROD, bundle, NEW_VERSION), writable=[env.tmp],
                timeout=budget.cap(BUNDLE_TIMEOUT, "make bundle VERSION=1.1.0"))
    assert done.returncode == 0, f"make bundle SITE={PROD} VERSION={NEW_VERSION} thoát mã {done.returncode}\n{output(done)}"
    assert (bundle / f"quillo-{NEW_VERSION}.tar").is_file(), f"Bundle VERSION={NEW_VERSION} không có quillo-{NEW_VERSION}.tar"
    vm_sh(m, f"rm -rf {REMOTE_BUNDLE}", 60)
    m.put(bundle, REMOTE_BUNDLE)
    env.timings["bundle-110"] = time.monotonic() - started
    stamp = vm_sh(m, "date +%s", 30).stdout.strip()
    common = (f"REMOTE_BUNDLE={REMOTE_BUNDLE}", f"REGISTRY={env.site.registry}", f"SECRETS_DIR={env.secrets_dir}")
    done = env.run(budget, "upgrade", UPGRADE_TIMEOUT, f"VERSION={NEW_VERSION}", *common)
    if done.returncode != 0:
        stage["failed"] = f"make upgrade thoát mã {done.returncode}"
        pytest.fail(f"make upgrade VERSION={NEW_VERSION} thoát mã {done.returncode}\n{output(done)}\n{k8s_diagnostics(m)}")
    stage["upgrade_output"] = done.stdout + done.stderr
    stage["upgraded"] = {"helm": helm_deployed(env), "version": healthz_version(env), "images": images(env)}
    pod = [p for p in release_pods(m) if p["metadata"]["labels"].get("app.kubernetes.io/component") == "api"
           and p.get("status", {}).get("phase") == "Running"]
    stage["api_created"] = pod[0]["metadata"]["creationTimestamp"] if pod else ""
    stage["dumps"] = vm_sh(m, f"find /home/fde -xdev -name 'quillo-*.dump' -newermt @{stamp} -printf '%T@ %p\\n'", 60
                           ).stdout.split("\n")
    stage["policy_upgrade"] = (vm_sh(m, NS_STATE, 60).stdout == env.ns_state, env.agent_state() == env.agent)
    marker = f"LV-{random.randrange(16 ** 6):06X}"
    years = random.randint(11, 29)
    files = {"file": ("Retention Agreement Larchmont.txt", NEW_DOC.format(years=years, marker=marker).encode(),
                      "text/plain")}
    response = requests.post(f"{env.api}/api/documents", headers={"Authorization": f"Bearer {env.admin}"},
                             files=files, data={"folder": "legal", "tags": "m09,ban-1-1"}, timeout=120)
    assert response.status_code == 201, f"Upload trên {NEW_VERSION} (có tags) trả {response.status_code}: {response.text[:300]}"
    stage["new_doc"] = response.json()["doc_id"]
    stage["new_question"] = "How many years must Larchmont Vault Services keep every archived box?"
    stage["before_rollback"] = {d["doc_id"]: d["chunks"] for d in env.documents()}
    done = env.run(budget, "rollback", ROLLBACK_TIMEOUT, *common)
    if done.returncode != 0:
        stage["failed"] = f"make rollback thoát mã {done.returncode}"
        pytest.fail(f"make rollback thoát mã {done.returncode}\n{output(done)}\n{k8s_diagnostics(m)}")
    stage["rollback_output"] = done.stdout + done.stderr
    stage["rolled"] = {"helm": helm_deployed(env), "version": healthz_version(env), "images": images(env)}
    cron = kubectl(m, "get cronjob quillo-connector -o json 2>/dev/null", 30).stdout
    stage["cron_image"] = (json.loads(cron)["spec"]["jobTemplate"]["spec"]["template"]["spec"]["containers"][0]["image"]
                           if cron.strip() else "")
    stage["after_rollback"] = {d["doc_id"]: d["chunks"] for d in env.documents()}
    stage["failed"] = ""
    return stage


def test_m09_upgrade_then_rollback(capstone, prod):
    need_files(capstone, *DELIVERY, "delivery/release.lock")
    budget = Budget()
    env = prod.ready(budget, DELIVERY)
    stage = upgrade_and_rollback(env, budget)
    up = stage["upgraded"]
    assert up["helm"]["app_version"] == NEW_VERSION and up["helm"]["chart"] == f"quillo-{NEW_VERSION}", (
        f"Sau make upgrade, revision deployed phải là chart quillo-{NEW_VERSION}: {up['helm']}")
    assert up["version"] == NEW_VERSION, f"/healthz sau make upgrade báo {up['version']}, cần {NEW_VERSION}"
    assert up["images"].get("api", "").endswith(f"quillo-api:{NEW_VERSION}"), f"Pod api sau nâng cấp: {up['images']}"
    all_pass(stage["upgrade_output"], "make upgrade")
    dumps = sorted(line.split(" ", 1) for line in stage["dumps"] if line.strip())
    assert dumps, "make upgrade phải backup database (ops/backup.sh, tệp quillo-*.dump trên jump host) trước helm upgrade"
    taken, path = dumps[0]
    api_started = calendar.timegm(time.strptime(stage["api_created"], "%Y-%m-%dT%H:%M:%SZ"))
    assert float(taken) <= api_started, "Bản backup phải xong trước khi pod api 1.1.0 được tạo (backup trước nâng cấp)"
    m = env.site.vm
    verified = vm_sh(m, f"cd {shlex.quote(str(Path(path).parent))} && sha256sum -c {shlex.quote(Path(path).name)}.sha256 && "
                        f"kubectl -n {NAMESPACE} exec -i statefulset/quillo-db -- pg_restore --list "
                        f"< {shlex.quote(path)} | grep -c 'TABLE DATA public documents'", 120)
    assert verified.returncode == 0, f"Bản backup {path} không hợp lệ (sha256 hoặc pg_restore --list): {verified.stderr[-300:]}"
    assert all(stage["policy_upgrade"]), "Trong lúc nâng cấp, quota/LimitRange/default-deny/PSA hoặc agent của IT bị đổi"
    down = stage["rolled"]
    assert down["helm"]["app_version"] == VERSION, f"Sau make rollback, revision deployed phải là bản {VERSION}: {down['helm']}"
    assert down["version"] == VERSION, f"/healthz sau make rollback báo {down['version']}, cần {VERSION}"
    stale = {c: image for c, image in down["images"].items() if c in ("api", "worker")
             and not image.endswith(f"quillo-api:{VERSION}")}
    assert not stale, f"Sau rollback api/worker vẫn chạy image khác {VERSION}: {stale}"
    assert not stage["cron_image"] or stage["cron_image"].endswith(f"quillo-api:{VERSION}"), (
        f"Sau rollback CronJob connector (ngoài Helm) vẫn dùng {stage['cron_image']}")
    all_pass(stage["rollback_output"], "make rollback")
    check_policy(env, "Sau rollback")
    leaks = env.leaked()
    assert not leaks, f"Output của make upgrade/rollback chứa {leaks} (client secret, mật khẩu)"


def test_m09_rollback_keeps_data(capstone, prod):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = prod.ready(budget, DELIVERY)
    stage = upgrade_and_rollback(env, budget)
    before, after = stage["before_rollback"], stage["after_rollback"]
    assert stage["new_doc"] in before, "Tài liệu nạp trên 1.1.0 không có trong danh sách trước rollback"
    assert after == before, (f"Rollback làm đổi dữ liệu: trước {len(before)} tài liệu/{sum(before.values())} chunk, "
                             f"sau {len(after)}/{sum(after.values())} (mất {sorted(set(before) - set(after))})")
    assert set(stage["docs"]) <= set(after), "Rollback làm mất tài liệu có từ trước nâng cấp"
    cited = ask(env, BASELINE, budget)
    assert cited and cited <= set(after) and cited & stage["baseline"], (
        f"Sau rollback câu hỏi chuẩn phải trích lại tài liệu cũ: trước {sorted(stage['baseline'])}, sau {sorted(cited)}")
    assert stage["new_doc"] in ask(env, stage["new_question"], budget), (
        "Sau rollback, tài liệu nạp trên 1.1.0 phải còn hỏi ra được (có trong trích dẫn)")


def test_m09_acceptance_catches_broken(capstone, prod):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    env = prod.ready(budget, DELIVERY)
    m = env.site.vm
    done = env.run(budget, "acceptance", ACCEPTANCE_TIMEOUT, f"SECRETS_DIR={env.secrets_dir}")
    assert done.returncode == 0, f"make acceptance trên hệ thống khoẻ thoát mã {done.returncode}\n{output(done)}"
    all_pass(done.stdout + done.stderr, "Hệ thống khoẻ")
    try:
        scaled = kubectl(m, "scale deployment/quillo-embed --replicas=0 && kubectl -n quillo wait --for=delete pod "
                            "-l app.kubernetes.io/component=embed --timeout=90s", 120)
        assert scaled.returncode == 0, f"Không tắt được embed: {scaled.stderr[-300:]}"
        broken = env.run(budget, "acceptance", ACCEPTANCE_TIMEOUT, f"SECRETS_DIR={env.secrets_dir}")
    finally:
        kubectl(m, "scale deployment/quillo-embed --replicas=1 && kubectl -n quillo rollout status "
                   "deployment/quillo-embed --timeout=120s", 150)
    text = broken.stdout + broken.stderr
    assert broken.returncode != 0, f"embed đã tắt mà make acceptance thoát 0\n{text[-2500:]}"
    health = items(text).get("health", [])
    assert health and health[-1][0] == "FAIL" and "embed" in health[-1][1], (
        f"Khi embed tắt, dòng của mục health phải là FAIL và nêu embed\n{text[-2500:]}")
    leaks = env.leaked()
    assert not leaks, f"Output của make acceptance chứa {leaks} (mật khẩu tài khoản nghiệm thu, client secret)"
