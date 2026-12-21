"""Hạ tầng chấm bài DSA của track FDE: hiệu chỉnh theo máy, chạy hàm có giới hạn, đối chứng lời giải ngây thơ.

Giới hạn thời gian tính theo đơn vị máy: `limit(units) = units × calibrate()`, kẹp trong [0,5 s; 60 s]. `calibrate()`
đo một workload Python cố định (sort 200k số, dict 200k khoá, vòng lặp 10^6) năm lần ngay trong phiên test và lấy
min, nên cùng một bài có giới hạn giây khác nhau trên máy nhanh và máy chậm. Hàm của người học chạy trong tiến trình
con `fork` (phiên riêng) và cả nhóm tiến trình bị `SIGKILL` khi quá hạn, nên lời giải sai độ phức tạp không treo test
và tiến trình cháu không sống sót.
"""

from __future__ import annotations

import builtins
import functools
import multiprocessing
import os
import pickle
import random
import resource
import signal
import time
import traceback
from dataclasses import dataclass
from typing import Any, Callable

import pytest

FLOOR = 0.5
CEILING = 60.0
GRACE = 0.25
CALIBRATION_RUNS = 5
CALIBRATION_SIZE = 200_000
CALIBRATION_LOOP = 1_000_000
CALIBRATION_SEED = 2026
MAX_SLOW_RUNS = 2
RESULT_SECONDS = 10.0
CALL_SECONDS = 60.0
MEMORY_GB = 4
_clock = time.perf_counter


class TooSlow(Exception):
    def __init__(self, seconds: float):
        super().__init__(f"Quá {seconds:.1f} s")
        self.seconds = seconds


@dataclass(frozen=True)
class Run:
    elapsed: float
    result: Any


class CallCounter:
    """Bọc `func` và đếm số lời gọi trong `calls`; dùng cho bài chấm theo số lần gọi thay vì thời gian."""

    def __init__(self, func: Callable):
        self._func = func
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self._func(*args, **kwargs)


def _workload(data: list[int]) -> float:
    start = _clock()
    sorted(data)
    {key: key for key in data}
    total = 0
    for i in range(CALIBRATION_LOOP):
        total += i
    return _clock() - start


@functools.cache
def calibrate() -> float:
    """Số giây của workload cố định trên máy này (min của 5 lần), tính một lần cho cả phiên."""
    data = random.Random(CALIBRATION_SEED).sample(range(10 * CALIBRATION_SIZE), CALIBRATION_SIZE)
    return min(_workload(data) for _ in range(CALIBRATION_RUNS))


def limit(units: float) -> float:
    return min(CEILING, max(FLOOR, units * calibrate()))


def _send_error(conn, exc: BaseException) -> None:
    kind = "exception" if isinstance(exc, Exception) else "base"
    mro = [(cls.__module__, cls.__qualname__) for cls in type(exc).__mro__]
    try:
        args = pickle.loads(pickle.dumps(exc.args))
    except Exception:
        args = None
    conn.send(("error", kind, mro, type(exc).__name__, str(exc), args, traceback.format_exc()))


def _limit_memory() -> None:
    with open("/proc/self/statm") as statm:
        mapped = int(statm.read().split()[0]) * resource.getpagesize()
    cap = mapped + MEMORY_GB * 2**30
    hard = resource.getrlimit(resource.RLIMIT_AS)[1]
    if hard != resource.RLIM_INFINITY:
        cap = min(cap, hard)
    resource.setrlimit(resource.RLIMIT_AS, (cap, hard))


def _child(conn, func: Callable, args: tuple, clock: Callable[[], float] = _clock) -> None:
    os.setsid()
    _limit_memory()
    try:
        start = clock()
        result = func(*args)
        elapsed = clock() - start
    except MemoryError:
        _send_error(conn, MemoryError(f"Hết bộ nhớ: lời gọi cấp phát quá {MEMORY_GB} GB (fdedsa.MEMORY_GB); "
                                      "kiểm lại cấu trúc dữ liệu hoặc độ phức tạp bộ nhớ mà README yêu cầu"))
        return
    except BaseException as exc:
        _send_error(conn, exc)
        return
    conn.send(("done", elapsed))
    try:
        conn.send(("result", result))
    except Exception as exc:
        _send_error(conn, RuntimeError(f"Kết quả không chuyển về được: {type(exc).__name__}: {exc}"))


def _rebuild(kind: str, mro: list[tuple[str, str]], name: str, message: str, args: tuple | None) -> Exception:
    for depth, (module, qualname) in enumerate(mro if kind == "exception" else ()):
        builtin = getattr(builtins, qualname, None) if module == "builtins" else None
        own = depth == 0
        if not isinstance(builtin, type) or not issubclass(builtin, Exception) or (builtin is Exception and not own):
            continue
        try:
            if own and args is not None:
                return builtin(*args)
            return builtin(message if own else f"{name}: {message}")
        except Exception:
            break
    return RuntimeError(f"{name}: {message}" if message else name)


def _receive(conn, proc) -> tuple:
    try:
        message = conn.recv()
    except EOFError:
        proc.join()
        raise RuntimeError(f"Tiến trình con thoát mã {proc.exitcode} mà không trả kết quả") from None
    except Exception as exc:
        raise RuntimeError(f"Kết quả không chuyển về được: {type(exc).__name__}: {exc}") from None
    if message[0] == "error":
        _tag, kind, mro, name, text, args, tb = message
        error = _rebuild(kind, mro, name, text, args)
        error.add_note(f"Traceback trong tiến trình con:\n{tb}")
        raise error
    return message


def run_limited(func: Callable, args: tuple, *, seconds: float) -> Run:
    """Chạy `func(*args)` trong tiến trình con `fork`, chỉ đo lời gọi; quá `seconds` thì SIGKILL và raise `TooSlow`.

    Con mở phiên riêng (`setsid`); khi xong hay quá hạn, cha `killpg` cả nhóm nên tiến trình cháu cũng bị giết. Con
    không phải daemon, nên hàm của người học dùng được `multiprocessing`.

    Đồng hồ là `time.perf_counter` gắn lúc import fdedsa (hàm của người học sửa `time.perf_counter` không ảnh hưởng);
    cha đo thêm thời gian thực từ lúc fork, quá `seconds + GRACE` cũng là `TooSlow`. Kết quả phải về trong
    `RESULT_SECONDS` sau khi lời gọi xong. Con bị giới hạn `RLIMIT_AS` ở vùng nhớ đã có lúc fork cộng `MEMORY_GB` GB;
    cấp phát vượt mức thành `MemoryError` nêu giới hạn đó.

    `args` dựng ở tiến trình cha trước khi fork, nên con sửa input cũng không ảnh hưởng lần chạy sau. Ngoại lệ trong
    con chuyển về cha (tên các lớp trong MRO, thông điệp, `args` nếu pickle được): lớp `Exception` có sẵn của Python
    được dựng lại đúng lớp với đúng `args` (`KeyError("k")` vẫn là `KeyError("k")`); lớp tự định nghĩa thành lớp có sẵn
    gần nhất trong MRO, thông điệp mở đầu bằng tên lớp gốc (`InputError(ValueError)` thành `ValueError("InputError:
    …")`); lớp chỉ kế thừa `Exception` hay `BaseException` (kể cả `KeyboardInterrupt`, `SystemExit`) thành
    `RuntimeError` nêu tên lớp; traceback của con nằm trong `__notes__`.
    """
    ctx = multiprocessing.get_context("fork")
    reader, writer = ctx.Pipe(duplex=False)
    proc = ctx.Process(target=_child, args=(writer, func, args), daemon=False)
    proc.start()
    started = _clock()
    writer.close()
    try:
        if not reader.poll(seconds + GRACE):
            raise TooSlow(seconds)
        elapsed = _receive(reader, proc)[1]
        if elapsed > seconds or _clock() - started > seconds + GRACE:
            raise TooSlow(seconds)
        if not reader.poll(RESULT_SECONDS):
            raise RuntimeError(f"Kết quả không về trong {RESULT_SECONDS:g} s sau khi lời gọi xong")
        return Run(elapsed, _receive(reader, proc)[1])
    finally:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.kill()
        proc.join()
        reader.close()


def call(func: Callable, *args, seconds: float = CALL_SECONDS) -> Any:
    """Gọi `func(*args)` trong tiến trình con và trả kết quả. Test đúng sai của bài DSA gọi hàm người học qua đây, không
    gọi thẳng trong tiến trình pytest, để cache toàn cục mà lời gọi tạo ra không lọt vào các lần đo `check_perf` sau."""
    return run_limited(func, args, seconds=seconds).result


def _too_slow_message(seconds: float, n: int, complexity: str) -> str:
    return (f"Quá {seconds:.1f} s ở n={n} (máy này: 1 đơn vị = {calibrate():.3f} s). "
            f"README yêu cầu {complexity}.")


def check_perf(func: Callable, make_input: Callable[[int], tuple], *, units: float, n: int, complexity: str,
               verify: Callable[[Any], bool] | None = None, repeats: int = 3) -> Run:
    """Chạy `func(*make_input(n))` tối đa `repeats` lần trong giới hạn `limit(units)`, trả lần nhanh nhất.

    `make_input(n)` trả tuple đối số, dựng một lần ở tiến trình cha. Một lần quá hạn (máy đang bận) chưa làm fail;
    fail khi `MAX_SLOW_RUNS` lần quá hạn hoặc không lần nào kịp. `verify(result)` trả False thì fail "Sai kết quả".
    """
    args = make_input(n)
    seconds = limit(units)
    runs, slow = [], 0
    for _ in range(repeats):
        try:
            runs.append(run_limited(func, args, seconds=seconds))
        except TooSlow:
            slow += 1
            if slow >= MAX_SLOW_RUNS:
                break
    if not runs or slow >= MAX_SLOW_RUNS:
        pytest.fail(_too_slow_message(seconds, n, complexity))
    best = min(runs, key=lambda run: run.elapsed)
    if verify is not None and not verify(best.result):
        pytest.fail(f"Sai kết quả ở n={n}.")
    return best


def expect_rejected(naive: Callable, make_input: Callable[[int], tuple], *, units: float, n: int) -> None:
    """Đối chứng cho `test_perf_naive_rejected` (chỉ chạy khi `SOLUTION=1`): lời giải ngây thơ phải `TooSlow`."""
    seconds = limit(units)
    try:
        run_limited(naive, make_input(n), seconds=seconds)
    except TooSlow:
        return
    pytest.fail(f"Lời giải ngây thơ chạy kịp {seconds:.1f} s ở n={n}: "
                "test hiệu năng không chặn được lời giải sai độ phức tạp.")
