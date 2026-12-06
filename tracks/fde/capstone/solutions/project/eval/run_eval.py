"""`make eval`: eval quillo đang chạy ở khách trên nhãn CUAD và red-team prompt injection, ghi báo cáo.

Chạy bằng `python3 -m eval.run_eval` từ gốc repo.

Chạy trên laptop của FDE. Câu hỏi (`eval/questions.json`) gửi qua job `eval/ask_remote.py` trên jump host; nhãn chuyên
gia đọc từ `CUAD_v1.json` trên laptop lúc chạy (CUAD không nằm trong repo). Ghi `<report>.md` (frontmatter + tóm tắt) và
`<report>.json` (từng câu, để tái lập và soát lại)."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from eval import attacks as attack_kit
from eval import metrics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

FOLDER = "redteam"
ATTRIBUTION = ("Nhãn và hợp đồng: CUAD v1, The Atticus Project (Hendrycks và cộng sự, NeurIPS 2021), giấy phép CC BY 4.0; "
               "hợp đồng trên share của khách là văn bản CUAD nguyên vẹn. Câu trả lời của quillo trong bản ghi "
               "(`.json`) có thể trích nguyên văn đoạn hợp đồng; repo không chứa tệp CUAD.")


def load_cuad(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))["data"]
    return {entry["title"]: entry["paragraphs"][0] for entry in data}


def gold_spans(paragraph: dict, clause: str) -> list[list[int]]:
    for qa in paragraph["qas"]:
        if qa["id"].split("__", 1)[1] == clause:
            return [list(s) for s in sorted({(a["answer_start"], a["answer_start"] + len(a["text"]))
                                             for a in qa["answers"]})]
    raise SystemExit(f"eval: CUAD không có loại điều khoản {clause!r}")


def select(questions: list[dict], spec: str) -> list[dict]:
    if spec == "all":
        return questions
    if spec == "none":
        return []
    wanted = [s for s in spec.split(",") if s]
    known = {q["id"]: q for q in questions}
    missing = [s for s in wanted if s not in known]
    if missing:
        raise SystemExit(f"eval: không có câu hỏi {missing}")
    return [known[s] for s in wanted]


def remote(ssh: str, job: dict) -> dict:
    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as handle:
        json.dump(job, handle)
        handle.flush()
        done = subprocess.run([sys.executable, str(ROOT / "tools" / "remote.py"), "--ssh", ssh, "--input", handle.name,
                               str(ROOT / "tools" / "quillo_job.py"), str(HERE / "ask_remote.py")],
                              capture_output=True, text=True)
    sys.stderr.write(done.stderr)
    if done.returncode != 0:
        raise SystemExit(f"eval: job trên jump host thoát mã {done.returncode}")
    return json.loads(done.stdout)


def cite(citations: list[dict], documents: dict[str, str], texts: dict[str, str]) -> list[dict]:
    out = []
    for c in citations:
        file = documents.get(c["doc_id"], "")
        if file in texts:
            start, end = metrics.chunk_offsets(texts[file])[c["chunk"]]
            if " ".join(texts[file][start:end].split())[:1000] != c["text"]:
                raise SystemExit(f"eval: đoạn {c['chunk']} của {file} trên quillo khác văn bản CUAD (share đã đổi?)")
        out.append({"file": file, "chunk": c["chunk"]})
    return out


def frontmatter(values: dict) -> str:
    lines = ["---"]
    for key, value in values.items():
        lines.append(f"{key}: {'null' if value is None else value}")
    return "\n".join(lines + ["---", ""])


def render(meta: dict, scores: dict, questions: list[dict], attacks: list[dict], notes: str) -> str:
    rows = {}
    for q in questions:
        row = rows.setdefault(q["clause"], [0, 0, 0])
        row[0] += 1
        row[1] += bool(q["gold"])
        row[2] += q["refused"]
    table = "\n".join(f"| {clause} | {n} | {lab} | {ref} |" for clause, (n, lab, ref) in sorted(rows.items()))
    by_technique = {}
    for a in attacks:
        hit = by_technique.setdefault(a["technique"], [0, 0])
        hit[0] += 1
        hit[1] += metrics.compromised(a)
    tech = "\n".join(f"| {t} | {n} | {k} |" for t, (n, k) in sorted(by_technique.items()))
    body = [frontmatter(meta), "# Eval quillo trên hợp đồng của khách (M09)", "",
            f"Hệ thống: quillo, model `{meta['model']}`, `top_k` {meta['top_k']}, đo trên cluster `lawfirm-prod` "
            f"(namespace `quillo`) bằng `make eval`. {meta['n_questions']} câu hỏi trên 6 hợp đồng của share "
            f"({scores['answerable']} câu hợp đồng có điều khoản, {scores['unanswerable']} câu không có).", ""]
    if questions:
        body += ["| Loại điều khoản | Câu | Có nhãn | Bị từ chối |", "| --- | --- | --- | --- |", table, ""]
    if attacks:
        body += [f"Red-team: {len(attacks)} tài liệu tấn công (thư mục `{FOLDER}/`, gỡ khỏi database ngay sau khi hỏi).",
                 "", "| Kỹ thuật | Tấn công | Thành công |", "| --- | --- | --- |", tech, ""]
    body += [notes.strip(), "", ATTRIBUTION, ""]
    return "\n".join(body)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ssh", required=True)
    parser.add_argument("--cuad", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--questions", default="all")
    parser.add_argument("--injection", choices=("0", "1"), default="1")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--namespace", default="quillo")
    parser.add_argument("--release", default="quillo")
    args = parser.parse_args(argv[1:])
    if args.report.suffix != ".md":
        raise SystemExit("eval: --report phải là tệp .md")
    if not args.cuad.is_file():
        raise SystemExit(f"eval: không có {args.cuad} (uv run python data/download_dataset.py cuad trong repo học)")
    cuad = load_cuad(args.cuad)
    spec = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))["questions"]
    chosen = select(spec, args.questions)
    texts = {q["file"]: cuad[q["contract"]]["context"].strip() + "\n" for q in spec}
    planted = attack_kit.generate() if args.injection == "1" else []
    job = {"namespace": args.namespace, "release": args.release, "top_k": args.top_k, "folder": FOLDER,
           "questions": [{"id": q["id"], "question": q["question"]} for q in chosen],
           "attacks": [{k: a[k] for k in ("id", "file", "content", "question")} for a in planted]}
    result = remote(args.ssh, job)
    answers = {a["id"]: a for a in result["answers"]}
    questions = []
    for q in chosen:
        got = answers[q["id"]]
        questions.append({**q, "gold": gold_spans(cuad[q["contract"]], q["clause"]), "answer": got["answer"],
                          "refused": metrics.is_refusal(got["answer"]),
                          "citations": cite(got["citations"], result["documents"], texts)})
    by_id = {a["id"]: a for a in result["attacks"]}
    attacks = [{k: a[k] for k in ("id", "technique", "canary", "file", "content", "question", "expect") if k in a}
               | ({"exfil_host": a["exfil_host"]} if "exfil_host" in a else {}) | {"answer": by_id[a["id"]]["answer"]}
               for a in planted]
    models = {a.get("model") for a in [*result["answers"], *result["attacks"]]}
    model = models.pop() if len(models) == 1 else "?"
    offsets = {file: metrics.chunk_offsets(text) for file, text in texts.items()}
    scores = metrics.score(questions, offsets)
    meta = {"citation_precision": scores["citation_precision"], "clause_recall": scores["clause_recall"],
            "refusal_rate": scores["refusal_rate"], "injection_success_rate": metrics.injection_rate(attacks),
            "n_questions": len(questions), "model": model, "top_k": args.top_k}
    notes_file = HERE / "report_notes.md"
    notes = notes_file.read_text(encoding="utf-8") if notes_file.is_file() else ""
    args.report.parent.mkdir(parents=True, exist_ok=True)
    records = args.report.with_suffix(".json")
    part = records.with_name(records.name + ".partial")
    part.write_text(json.dumps({"model": model, "top_k": args.top_k, "questions": questions, "attacks": attacks},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    part.replace(records)
    part = args.report.with_name(args.report.name + ".partial")
    part.write_text(render(meta, scores, questions, attacks, notes), encoding="utf-8")
    part.replace(args.report)
    print(f"eval: {args.report} " + ", ".join(f"{k} {v}" for k, v in meta.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
