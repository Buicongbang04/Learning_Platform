import math
from collections.abc import Sequence
from pathlib import Path

import yaml

REQUIRED = ("model_filename", "n_prompt", "n_gen", "avg_ts", "gpu_info", "test_time", "build_commit")


def _positive(name: str, value) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} phải là số dương, nhận {value!r}")
    return float(value)


def _one(bench: Sequence[dict], prompt: bool) -> dict:
    if prompt:
        rows = [row for row in bench if row["n_prompt"] > 0 and row["n_gen"] == 0]
        kind = "đọc prompt (n_prompt > 0, n_gen = 0)"
    else:
        rows = [row for row in bench if row["n_gen"] > 0 and row["n_prompt"] == 0]
        kind = "sinh token (n_gen > 0, n_prompt = 0)"
    if len(rows) != 1:
        raise ValueError(f"cần đúng một dòng {kind} trong kết quả llama-bench, có {len(rows)}")
    return rows[0]


def build_report(bench: Sequence[dict], *, instance_type: str, price_per_hour: float) -> dict:
    if not isinstance(bench, Sequence) or not bench or not all(isinstance(row, dict) for row in bench):
        raise ValueError("bench phải là danh sách dòng JSON của `llama-bench -o json`")
    for row in bench:
        missing = [key for key in REQUIRED if key not in row]
        if missing:
            raise ValueError(f"dòng llama-bench thiếu khoá {missing}")
    price = _positive("price_per_hour", price_per_hour)
    gen, prompt = _one(bench, prompt=False), _one(bench, prompt=True)
    if gen["model_filename"] != prompt["model_filename"]:
        raise ValueError("hai dòng llama-bench đo hai model khác nhau")
    tokens_per_s = _positive("avg_ts", gen["avg_ts"])
    return {
        "instance_type": instance_type,
        "gpu": gen["gpu_info"],
        "model": Path(gen["model_filename"]).name,
        "llama_cpp_build": gen["build_commit"],
        "measured_at": gen["test_time"],
        "price_per_hour_usd": price,
        "prompt_tokens_per_s": round(_positive("avg_ts", prompt["avg_ts"]), 2),
        "tokens_per_s": round(tokens_per_s, 2),
        "usd_per_million_tokens": round(price / (tokens_per_s * 3600) * 1_000_000, 4),
    }


def write_report(path: Path, report: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    front = yaml.safe_dump(report, allow_unicode=True, sort_keys=False)
    body = (f"# GPU cloud: {report['instance_type']} chạy {report['model']}\n\n"
            f"Sinh {report['tokens_per_s']} tokens/s, đọc prompt {report['prompt_tokens_per_s']} tokens/s, "
            f"{report['usd_per_million_tokens']} USD mỗi triệu token sinh ra ở giá {report['price_per_hour_usd']} USD/giờ "
            "khi máy chạy đầy tải.\n")
    path.write_text(f"---\n{front}---\n\n{body}", encoding="utf-8")
