"""Workload của IT trong namespace `quillo` cho cảnh production của M09–M10 (chỉ nằm trong solutions/, bộ chấm nạp theo
đường dẫn; người học không cần đọc để làm bài).

Chỗ hỏng thật của production: agent backup của IT dùng chung `quillo-quota`. Cỡ của nó tính lúc dựng cảnh để phần
`limits.memory` còn lại đủ cho quillo đang chạy nhưng **thiếu 64 MiB cho một pod api thứ hai**: mọi rolling update của
Deployment api (mặc định `maxSurge` 1, `maxUnavailable` 0 với 1 replica) kẹt ở `FailedCreate ... exceeded quota`, nên
`helm upgrade --wait` hết giờ. Cách xử lý chấp nhận được (không đụng quota, LimitRange hay agent): xem SOLUTION.md."""

import pytest

HEADROOM_SHORT_MIB = 64
MIN_AGENT_MIB = 32


def agent_limit_mib(api_limit_bytes: float, free_bytes: float) -> int:
    return int((free_bytes - api_limit_bytes) / 2 ** 20) + HEADROOM_SHORT_MIB


def start(env, budget, kit) -> str:
    m = env.site.vm
    api = kit.kjson(m, "get deployment quillo-api")["spec"]["template"]["spec"]["containers"]
    need = sum(kit.quantity((c.get("resources") or {}).get("limits", {}).get("memory", 0)) for c in api)
    free = min(kit.quantity(q["status"]["hard"]["limits.memory"])
               - kit.quantity(q["status"]["used"].get("limits.memory", 0))
               for q in kit.kjson(m, "get resourcequota")["items"] if "limits.memory" in q["status"].get("hard", {}))
    limit = agent_limit_mib(need, free)
    if limit < MIN_AGENT_MIB:
        pytest.fail(f"Namespace của snapshot không như mong đợi (còn {free / 2 ** 20:.0f} MiB); dựng lại snapshot "
                    f"{kit.M07_SNAPSHOT}")
    done = kit.vm_stdin(m, f"kubectl -n {kit.NAMESPACE} apply -f -", kit.agent_manifest("32Mi", f"{limit}Mi"),
                        budget.cap(60, "workload của IT"))
    assert done.returncode == 0, f"Không tạo được workload của IT: {done.stderr[-300:]}"
    wait = int(budget.cap(90, "workload của IT"))
    done = kit.vm_sh(m, f"kubectl -n {kit.NAMESPACE} rollout status deployment/{kit.AGENT} --timeout={wait}s", wait + 15)
    assert done.returncode == 0, f"Workload của IT không lên: {done.stdout}{done.stderr}\n{kit.k8s_diagnostics(m)}"
    return env.agent_state()
