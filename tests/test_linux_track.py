"""Validator nội dung track Linux: track.json, README, module, bộ bài của linuxkit, capstone."""

import ast
import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

import linuxkit
import linuxvm
from tests.linux_console import check_document, matches, uses_vm
from tests.test_fde_track import (
    LEVELS,
    check_exercise,
    check_interview,
    check_milestone_doc,
    check_module_readme,
    exercise_dirs,
    h2_titles,
    mermaid_blocks,
    split_frontmatter,
)

TRACK = Path(__file__).resolve().parents[1] / "tracks" / "linux"
MODULES = TRACK / "modules"
READY_MODULES = ["00-introduction", "01-files-navigation", "02-shell-essentials", "03-keyboard-speed", "04-redirects-pipes", "05-find-archive", "06-text-processing", "07-grep-sed-awk", "08-editors", "09-permissions-users", "10-processes", "11-services-packages", "12-disks-boot", "13-networking-remote", "14-shell-programming", "15-server-review-troubleshooting", "16-containers-inside"]
READY_MILESTONES = ["m01", "m02", "m03", "m04", "m05", "m06"]
MILESTONE_AFTER = {"m01": "05-find-archive", "m02": "08-editors", "m03": "11-services-packages", "m04": "13-networking-remote", "m05": "14-shell-programming", "m06": "16-containers-inside"}
SET_COUNTS = {"basic": (2, 3), "intermediate": (1, 2), "advanced": (1, 1)}
TEST_FILE = "from linuxkit import check_set\n\n\ndef test_missions():\n    check_set(__file__)\n"
QUICK_TABLE = re.compile(r"^#{2,3} .*Bảng tra nhanh", re.M)


def play_command(key: str) -> str:
    return f"uv run python -m linuxkit play {key}"


def check_missions(folder: Path, answers: Path, hints: tuple[int, int]) -> list[str]:
    """`hints`: số gợi ý ít nhất và nhiều nhất, chưa kể lời giải."""
    needed = [folder / "missions.yaml", folder / "scene.py", answers / "solution.yaml"]
    if absent := [f"{path}: thiếu tệp" for path in needed if not path.is_file()]:
        return absent
    data = yaml.safe_load(needed[0].read_text(encoding="utf-8"))
    missions = data["missions"]
    ids = [mission["id"] for mission in missions]
    solutions = yaml.safe_load(needed[2].read_text(encoding="utf-8"))
    functions = {node.name for node in ast.parse(needed[1].read_text(encoding="utf-8")).body if isinstance(node, ast.FunctionDef)}
    errors = [] if data.get("title") else [f"{folder}: thiếu title"]
    low, high = (1, 1) if folder.name == linuxkit.EXAM else (5, 8)
    if not low <= len(missions) <= high:
        errors.append(f"{folder}: có {len(missions)} nhiệm vụ, cần {low}–{high}")
    if len(set(ids)) != len(ids):
        errors.append(f"{folder}: id nhiệm vụ bị trùng")
    if set(solutions) != set(ids):
        errors.append(f"{answers}: lời giải không khớp nhiệm vụ: {sorted(set(solutions) ^ set(ids))}")
    for mission in missions:
        name = mission["id"].replace("-", "_")
        for function in (f"setup_{name}", f"check_{name}"):
            if function not in functions:
                errors.append(f"{folder}: scene.py thiếu {function}")
        if not hints[0] <= len(mission.get("hints", [])) <= hints[1]:
            errors.append(f"{folder}: {mission['id']} có {len(mission.get('hints', []))} gợi ý, cần {hints[0]}–{hints[1]}")
        solution = solutions.get(mission["id"]) or {}
        if not solution.get("type") or not solution.get("note"):
            errors.append(f"{answers}: {mission['id']} thiếu type hoặc note")
        for item in [*(solution.get("type") or []), *sum(solution.get("also", []) + solution.get("wrong", []), [])]:
            if not isinstance(item, str) and set(item) not in ({"raw", "show"}, {"wait"}):
                errors.append(f"{answers}: {mission['id']} phím thô cần đúng raw và show")
    for field in ("also", "wrong"):
        if not any(solution.get(field) for solution in solutions.values()):
            errors.append(f"{answers}: solution.yaml chưa có '{field}' nào")
    return errors


def check_linux_exercise(ex_dir: Path) -> list[str]:
    module, level = ex_dir.parents[2], ex_dir.parent.name
    errors = check_exercise(ex_dir) + check_missions(ex_dir, module / "solutions" / level / ex_dir.name, (1, 2))
    test = ex_dir / "tests" / "test_missions.py"
    if not test.is_file() or test.read_text(encoding="utf-8") != TEST_FILE:
        errors.append(f"{test}: phải đúng nguyên mẫu trong CONTENT_SPEC.md")
    data, _ = split_frontmatter((ex_dir / "README.md").read_text(encoding="utf-8")) if (ex_dir / "README.md").is_file() else ({}, "")
    key = f"{module.name[:2]}/{level}/{ex_dir.name[:2]}"
    if play_command(key) not in ((data or {}).get("run") or []):
        errors.append(f"{ex_dir}/README.md: 'run' phải có '{play_command(key)}'")
    return errors


def check_linux_module(module: Path) -> list[str]:
    errors = check_module_readme(module / "README.md") + check_interview(module / "interview.md")
    if (module / "README.md").is_file() and not QUICK_TABLE.search((module / "README.md").read_text(encoding="utf-8")):
        errors.append(f"{module}/README.md: thiếu phần Bảng tra nhanh")
    for level in LEVELS:
        count = len([d for d in exercise_dirs(module) if d.parent.name == level])
        low, high = SET_COUNTS[level]
        if not low <= count <= high:
            errors.append(f"{module}: có {count} bộ bài {level}, cần {low}–{high}")
    if len(exercise_dirs(module)) < 4:
        errors.append(f"{module}: cần ít nhất 4 bộ bài")
    return errors


def clean(errors: list[str]) -> None:
    assert not errors, "\n" + "\n".join(errors)


def track() -> dict:
    return json.loads((TRACK / "track.json").read_text(encoding="utf-8"))


def test_track_json():
    data = track()
    assert (data["id"], data["name"], data["status"], data["order"]) == ("linux", "Linux", "active", 7)
    assert [m["id"] for m in data["modules"]] == READY_MODULES
    assert all(m["title"] and m["summary"] and len(m["topics"]) >= 3 for m in data["modules"])
    milestones = data.get("capstone", {}).get("milestones", [])
    assert [m["id"] for m in milestones] == READY_MILESTONES
    for milestone in milestones:
        assert milestone["after"] == MILESTONE_AFTER[milestone["id"]]
        clean(check_milestone_doc(TRACK / milestone["doc"]))


def test_no_undeclared_module():
    assert sorted(p.name for p in MODULES.iterdir() if (p / "README.md").is_file()) == READY_MODULES


def test_track_readme():
    text = (TRACK / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# ") and mermaid_blocks(text) >= 1
    for module in READY_MODULES:
        assert f"modules/{module}/README.md" in text, module


@pytest.mark.parametrize("module", READY_MODULES)
def test_module(module):
    clean(check_linux_module(MODULES / module))


@pytest.mark.parametrize("module", READY_MODULES)
def test_theory_commands_are_real(module):
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        pytest.skip("Cần Docker đang chạy: https://docs.docker.com/engine/install/")
    if uses_vm(MODULES / module / "README.md"):
        if not linuxvm.available():
            pytest.skip(linuxvm.NEED_KVM)
        linuxvm.ensure_golden()
    linuxkit.ensure_image()
    clean(check_document(MODULES / module / "README.md"))


def test_console_output_matching():
    assert matches("a … c\n", "a bb c\n") and matches("x\n…\n", "x\n1\n2\n") and matches("", "")
    assert matches("4 Dec 23 05:27 a\n", "4 Jan  2 17:00 a\n")
    assert not matches("a\n", "b\n") and not matches("", "x\n") and not matches("x\n", "x\ny\n")


def test_every_set_on_disk():
    clean([error for module in sorted(MODULES.iterdir()) for ex_dir in exercise_dirs(module) for error in check_linux_exercise(ex_dir)])


@pytest.mark.parametrize("milestone", READY_MILESTONES)
def test_capstone_missions(milestone):
    capstone = TRACK / "capstone"
    clean(check_missions(capstone / "missions" / milestone, capstone / "solutions" / milestone, (0, 0)))
    doc = next((capstone / "milestones").glob(f"{milestone}-*.md")).read_text(encoding="utf-8")
    assert play_command(milestone) in doc
    assert h2_titles((capstone / "README.md").read_text(encoding="utf-8"))


README = """---
title: Thử
level: basic
files:
  - path: tests/test_missions.py
    note: Không sửa
run:
  - uv run python -m linuxkit play 90/basic/01
---

## Mục tiêu

x

## Đề bài

x

## Tiêu chí đạt

- x

## Gợi ý

x
"""


@pytest.fixture
def ex_dir(tmp_path):
    ids = ["mot", "hai", "ba", "bon", "nam"]
    exercise = tmp_path / "90-thu/exercises/basic/01-thu"
    answers = tmp_path / "90-thu/solutions/basic/01-thu"
    (exercise / "tests").mkdir(parents=True)
    answers.mkdir(parents=True)
    (exercise / "README.md").write_text(README)
    (exercise / "tests/test_missions.py").write_text(TEST_FILE)
    (exercise / "missions.yaml").write_text(yaml.safe_dump({"title": "t", "missions": [{"id": i, "task": "t", "hints": ["h"]} for i in ids]}))
    (exercise / "scene.py").write_text("".join(f"def setup_{i}(): ...\ndef check_{i}(): ...\n" for i in ids))
    (answers / "solution.yaml").write_text(yaml.safe_dump({i: {"type": ["x"], "note": "n", "also": [["y"]], "wrong": [["z"]]} for i in ids}))
    (answers / "SOLUTION.md").write_text("# x\n")
    return exercise


def test_valid_set(ex_dir):
    assert check_linux_exercise(ex_dir) == []


@pytest.mark.parametrize(
    "file,old,new,message",
    [
        ("scene.py", "check_ba", "check_khac", "thiếu check_ba"),
        ("missions.yaml", "id: hai", "id: mot", "bị trùng"),
        ("missions.yaml", "- h\n  id: ba", "- h\n  - h\n  - h\n  id: ba", "ba có 3 gợi ý"),
        ("missions.yaml", "title: t", "title: ''", "thiếu title"),
        ("tests/test_missions.py", "check_set(__file__)", "pass", "nguyên mẫu"),
        ("README.md", "play 90/basic/01", "play 91/basic/01", "'run' phải có"),
        ("../../../solutions/basic/01-thu/solution.yaml", "note: n", "note: ''", "thiếu type hoặc note"),
        ("../../../solutions/basic/01-thu/solution.yaml", "- x", "- raw: x", "raw và show"),
        ("../../../solutions/basic/01-thu/solution.yaml", "also:", "khac:", "chưa có 'also'"),
        ("../../../solutions/basic/01-thu/solution.yaml", "nam:", "tam:", "không khớp nhiệm vụ"),
    ],
)
def test_broken_set_is_reported(ex_dir, file, old, new, message):
    path = ex_dir / file
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))
    assert any(message in error for error in check_linux_exercise(ex_dir)), check_linux_exercise(ex_dir)


@pytest.mark.parametrize("count", [4, 9])
def test_wrong_number_of_missions(ex_dir, count):
    data = yaml.safe_load((ex_dir / "missions.yaml").read_text())
    data["missions"] = (data["missions"] * 2)[:count]
    (ex_dir / "missions.yaml").write_text(yaml.safe_dump(data))
    assert any(f"{count} nhiệm vụ, cần 5–8" in error for error in check_linux_exercise(ex_dir))


def test_exam_has_exactly_one_mission(ex_dir):
    answers = ex_dir.parents[2] / "solutions" / "basic" / ex_dir.name
    folder = ex_dir.rename(ex_dir.parent / linuxkit.EXAM)
    assert any("cần 1–1" in error for error in check_missions(folder, answers, (0, 9)))


@pytest.mark.parametrize("file", ["missions.yaml", "scene.py"])
def test_missing_file_is_reported(ex_dir, file):
    (ex_dir / file).unlink()
    assert any(file in error and "thiếu tệp" in error for error in check_linux_exercise(ex_dir))


def test_too_many_sets(ex_dir):
    for number in range(2, 5):
        (ex_dir.parent / f"0{number}-them").mkdir()
    assert "có 4 bộ bài basic, cần 2–3" in "\n".join(check_linux_module(ex_dir.parents[2]))


def test_module_rules(ex_dir):
    (ex_dir.parents[2] / "README.md").write_text("# Tên\n")
    errors = "\n".join(check_linux_module(ex_dir.parents[2]))
    assert "thiếu phần Bảng tra nhanh" in errors
    assert "bộ bài basic, cần 2–3" in errors and "ít nhất 4 bộ bài" in errors and "README.md" in errors
