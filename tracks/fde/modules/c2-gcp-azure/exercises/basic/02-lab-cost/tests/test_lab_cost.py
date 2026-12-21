import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
CAP = 5
MUST_PRICE = ("e2-standard-2", "persistent disk", "Cloud Storage", "IAP")
MUST_AVOID = ("Cloud NAT", "external IP")


def test_cost_table():
    problems = fdecloud.cost_problems(ex.path("COST.md"), cap_usd=CAP)
    assert not problems, "\n".join(problems)


def test_cost_covers_lab_resources():
    text = ex.read("COST.md")
    table = "\n".join(line for line in text.splitlines() if line.strip().startswith("|")).casefold()
    missing = [name for name in MUST_PRICE if name.casefold() not in table]
    assert not missing, f"bảng chi phí thiếu dòng cho: {missing}"
    assert "dự phòng" in table or "quên" in table, "cần một dòng dự phòng cho trường hợp quên destroy"
    avoided = [name for name in MUST_AVOID if name.casefold() not in text.casefold()]
    assert not avoided, f"nêu lý do không dùng: {avoided}"
