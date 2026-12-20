"""Test cho fdedsa: hiệu chỉnh máy, chạy có giới hạn trong tiến trình con, đối chứng lời giải ngây thơ."""

import multiprocessing
import os
import subprocess
import time
from pathlib import Path

import pytest

import fdedsa


def _spin():
    while True:
        pass


def _spin_with_pid(path):
    Path(path).write_text(str(os.getpid()))
    _spin()


def _boom():
    raise ValueError("x")


def _quadratic_dedupe(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def _numbers(n):
    return (list(range(n, 0, -1)),)


def test_limit_scales_with_calibration(monkeypatch):
    monkeypatch.setattr(fdedsa, "calibrate", lambda: 0.02)
    assert fdedsa.limit(10) == 0.5
    monkeypatch.setattr(fdedsa, "calibrate", lambda: 0.2)
    assert fdedsa.limit(10) == pytest.approx(2.0)
    assert fdedsa.limit(1000) == 60.0


def test_calibrate_cached_and_positive():
    first = fdedsa.calibrate()
    assert 0 < first < 10
    assert fdedsa.calibrate() == first


def test_runaway_killed_within_budget(tmp_path):
    pid_file = tmp_path / "pid"
    start = time.monotonic()
    with pytest.raises(fdedsa.TooSlow) as excinfo:
        fdedsa.run_limited(_spin_with_pid, (pid_file,), seconds=1.0)
    assert time.monotonic() - start <= 2.0
    assert excinfo.value.seconds == 1.0
    assert not Path(f"/proc/{pid_file.read_text()}").exists()
    assert not multiprocessing.active_children()


def _spawn_and_spin(path):
    sleeper = subprocess.Popen(["sleep", "60"])
    Path(path).write_text(str(sleeper.pid))
    _spin()


def _gone(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


def test_grandchild_killed_with_group(tmp_path):
    pid_file = tmp_path / "pid"
    with pytest.raises(fdedsa.TooSlow):
        fdedsa.run_limited(_spawn_and_spin, (pid_file,), seconds=0.5)
    pid = int(pid_file.read_text())
    deadline = time.monotonic() + 2.0
    while not _gone(pid) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert _gone(pid)


def test_exception_propagates():
    with pytest.raises(ValueError, match="x") as excinfo:
        fdedsa.run_limited(_boom, (), seconds=5.0)
    assert any("_boom" in note for note in excinfo.value.__notes__)


def test_run_returns_result_and_isolates_input():
    data = [3, 1, 2]
    run = fdedsa.run_limited(lambda xs: (xs.sort(), xs)[1], (data,), seconds=5.0)
    assert run.result == [1, 2, 3]
    assert data == [3, 1, 2]
    assert 0 <= run.elapsed < 5.0


def test_unpicklable_result_and_exception_reported():
    with pytest.raises(RuntimeError, match="Kết quả không chuyển về được"):
        fdedsa.run_limited(lambda: (lambda: 1), (), seconds=5.0)

    class Local(Exception):
        pass

    def raise_local():
        raise Local("y")

    with pytest.raises(RuntimeError, match="Local: y"):
        fdedsa.run_limited(raise_local, (), seconds=5.0)


def test_child_exit_without_result_fails():
    with pytest.raises(RuntimeError, match="mã 3"):
        fdedsa.run_limited(os._exit, (3,), seconds=5.0)


def test_reference_passes_with_cpu_hog():
    hogs = [multiprocessing.get_context("fork").Process(target=_spin, daemon=True) for _ in range(2)]
    for hog in hogs:
        hog.start()
    try:
        fdedsa.check_perf(sorted, _numbers, units=20, n=200_000, complexity="O(n log n)",
                          verify=lambda out: out == list(range(1, 200_001)))
        with pytest.raises(fdedsa.TooSlow):
            fdedsa.run_limited(_quadratic_dedupe, _numbers(200_000), seconds=fdedsa.limit(20))
    finally:
        for hog in hogs:
            hog.kill()
            hog.join()


def test_call_counter():
    counter = fdedsa.CallCounter(lambda x: x * 2)
    assert counter.calls == 0
    assert [counter(1), counter(2), counter(3)] == [2, 4, 6]
    assert counter.calls == 3


def test_check_perf_message_names_complexity(monkeypatch):
    monkeypatch.setattr(fdedsa, "calibrate", lambda: 0.001)
    start = time.monotonic()
    with pytest.raises(pytest.fail.Exception) as excinfo:
        fdedsa.check_perf(time.sleep, lambda n: (30,), units=1, n=10, complexity="O(n log n)", repeats=2)
    message = str(excinfo.value)
    assert "Quá 0.5 s ở n=10" in message
    assert "1 đơn vị = 0.001 s" in message
    assert "README yêu cầu O(n log n)" in message
    assert time.monotonic() - start < 5.0


def test_check_perf_verify_and_min():
    run = fdedsa.check_perf(sorted, _numbers, units=20, n=1000, complexity="O(n log n)", repeats=3,
                            verify=lambda out: out == list(range(1, 1001)))
    assert run.result == list(range(1, 1001))
    with pytest.raises(pytest.fail.Exception, match="Sai kết quả ở n=1000"):
        fdedsa.check_perf(sorted, _numbers, units=20, n=1000, complexity="O(n log n)", verify=lambda out: False)


def test_expect_rejected(monkeypatch):
    monkeypatch.setattr(fdedsa, "calibrate", lambda: 0.001)
    fdedsa.expect_rejected(_quadratic_dedupe, _numbers, units=1, n=200_000)
    with pytest.raises(pytest.fail.Exception, match="không chặn được lời giải sai độ phức tạp"):
        fdedsa.expect_rejected(sorted, _numbers, units=1, n=1000)
