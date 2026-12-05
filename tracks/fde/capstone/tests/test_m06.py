import json
import secrets
import shlex
import time
from contextlib import ExitStack
from pathlib import Path

import pytest
import requests
import yaml

import fdekit
from capstonekit import (
    BUNDLE_TIMEOUT,
    DEPLOY_TIMEOUT,
    MEMORY_MB,
    NAMESPACE,
    PORT,
    PROD,
    RELEASE,
    REMOTE_BUNDLE,
    VERSION,
    Budget,
    admin_token,
    big_tmp,
    build_bundle,
    k8s_diagnostics,
    kjson,
    kubectl,
    make_on,
    need_files,
    output,
    port_forward,
    registry_tags,
    release,
    vm_sh,
    wait_workloads,
)

DELIVERY = ("Makefile", "delivery/fetch_release.sh", f"sites/{PROD}.conf")
SITE_VAR = f"SITE={PROD}"
READY_WAIT = 90
ASK_TIMEOUT = 120
PROBE = "fde-test-probe"
PROBE_LABELS = {"app.kubernetes.io/name": "quillo", "app.kubernetes.io/instance": RELEASE,
                "app.kubernetes.io/component": "probe"}
PROBE_YAML = f"""apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {{name: {PROBE}-egress}}
spec:
  podSelector: {{matchLabels: {json.dumps(PROBE_LABELS)}}}
  policyTypes: [Egress]
  egress: [{{to: [{{podSelector: {{}}}}]}}]
---
apiVersion: v1
kind: Pod
metadata:
  name: {PROBE}
  labels: {json.dumps(PROBE_LABELS)}
spec:
  automountServiceAccountToken: false
  terminationGracePeriodSeconds: 0
  securityContext: {{runAsNonRoot: true, runAsUser: 65534, runAsGroup: 65534, seccompProfile: {{type: RuntimeDefault}}}}
  containers:
    - name: probe
      image: rancher/mirrored-library-busybox:1.37.0
      imagePullPolicy: IfNotPresent
      command: [sleep, "3600"]
      securityContext: {{allowPrivilegeEscalation: false, capabilities: {{drop: [ALL]}}}}
      resources: {{requests: {{cpu: 10m, memory: 16Mi}}, limits: {{cpu: 100m, memory: 32Mi}}}}
"""
GUARDED = {"db": 5432, "llm": 8080, "embed": 8080}
STATE = ("kubectl get networkpolicy default-deny -o jsonpath='{.spec}'; echo; "
         "kubectl get resourcequota -o jsonpath='{range .items[*]}{.metadata.name}={.spec}{\"\\n\"}{end}'; "
         "kubectl get limitrange -o jsonpath='{range .items[*]}{.metadata.name}={.spec}{\"\\n\"}{end}'; "
         f"kubectl get namespace {NAMESPACE} -o jsonpath='{{.metadata.labels}}'")
CONNECT = ("import socket, sys\n"
           "try:\n    socket.create_connection((sys.argv[1], int(sys.argv[2])), 3).close()\n"
           "except OSError as e:\n    print(e); sys.exit(1)")


class Prod:
    """Một máy lawfirm-prod dùng chung cho cả milestone, dựng lần đầu khi test cần (lỗi dựng là FAIL của test, không
    phải ERROR): bundle SITE=lawfirm-prod dựng trên máy bạn rồi chép vào /home/fde/bundle; `make deploy` chạy một lần."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.stack = ExitStack()
        self.site: fdekit.Site | None = None
        self.before = ""
        self.deploy: str | None = None
        self.failed = ""
        self.timings: dict[str, float] = {}

    def ready(self, budget: Budget) -> "Prod":
        if self.site is not None:
            return self
        if self.failed:
            pytest.fail(f"Máy lawfirm-prod chưa dựng được ở test trước: {self.failed}")
        need_files(self.repo, *DELIVERY)
        release()
        self.failed = "make bundle, boot hoặc chép bundle lỗi (xem test đầu tiên của milestone)"
        started = time.monotonic()
        bundle = Path(self.stack.enter_context(big_tmp())) / "bundle"
        build_bundle(self.repo, PROD, bundle, budget.cap(BUNDLE_TIMEOUT, "make bundle"))
        self.timings["bundle"] = time.monotonic() - started
        site = self.stack.enter_context(fdekit.customer_site(PROD, memory_mb=MEMORY_MB, forwards=(PORT,)))
        self.before = vm_sh(site.vm, STATE, 60).stdout
        assert "podSelector" in self.before, f"Không đọc được NetworkPolicy default-deny của khách:\n{self.before}"
        site.vm.put(bundle, REMOTE_BUNDLE)
        self.timings["boot+copy"] = time.monotonic() - started - self.timings["bundle"]
        self.site = site
        self.failed = ""
        return self

    def deployed(self, budget: Budget) -> fdekit.VM:
        """Chạy `make deploy SITE=lawfirm-prod` một lần; test sau dùng lại kết quả."""
        self.ready(budget)
        m = self.site.vm
        if self.deploy is None:
            self.deploy = "make deploy bị dừng giữa chừng (quá thời gian hoặc lỗi của bộ chấm, xem test đầu tiên)"
            started = time.monotonic()
            done = make_on(self.repo, m, "deploy", budget.cap(DEPLOY_TIMEOUT, "make deploy"), SITE_VAR,
                           f"REGISTRY={self.site.registry}")
            self.timings["deploy"] = time.monotonic() - started
            self.deploy = "" if done.returncode == 0 else (f"make deploy thoát mã {done.returncode}\n{output(done)}\n"
                                                           f"{k8s_diagnostics(m)}")
            if not self.deploy:
                wait_workloads(m, budget.cap(READY_WAIT, "chờ workload sẵn sàng"))
        if self.deploy:
            pytest.fail(f"make {SITE_VAR} deploy chưa thành công trên máy này (xem test_m06_helm_namespace_scoped):\n"
                        f"{self.deploy}")
        return m


@pytest.fixture(scope="module")
def prod(capstone):
    holder = Prod(capstone)
    with holder.stack:
        yield holder
    print("thời gian (s): " + ", ".join(f"{k} {v:.1f}" for k, v in holder.timings.items()))


def release_pods(m) -> list[dict]:
    pods = kjson(m, f"get pods -l app.kubernetes.io/instance={RELEASE}")["items"]
    return [p for p in pods if p["metadata"]["labels"].get("app.kubernetes.io/component") != "probe"]


def cluster_kinds(m) -> set[str]:
    raw = vm_sh(m, "kubectl api-resources --namespaced=false --no-headers", 60)
    assert raw.returncode == 0, f"kubectl api-resources lỗi: {raw.stderr[-500:]}"
    return {line.split()[-1] for line in raw.stdout.splitlines() if line.strip()}


def containers(pod: dict) -> list[dict]:
    return [*pod["spec"].get("initContainers", []), *pod["spec"]["containers"]]


def restricted_problems(pod: dict) -> list[str]:
    name = pod["metadata"]["name"]
    pod_ctx = pod["spec"].get("securityContext") or {}
    problems = []
    for c in containers(pod):
        ctx = c.get("securityContext") or {}
        if not ctx.get("runAsNonRoot", pod_ctx.get("runAsNonRoot")):
            problems.append(f"{name}/{c['name']}: thiếu runAsNonRoot: true")
        seccomp = (ctx.get("seccompProfile") or pod_ctx.get("seccompProfile") or {}).get("type")
        if seccomp not in ("RuntimeDefault", "Localhost"):
            problems.append(f"{name}/{c['name']}: seccompProfile phải là RuntimeDefault")
        if ctx.get("allowPrivilegeEscalation") is not False:
            problems.append(f"{name}/{c['name']}: allowPrivilegeEscalation phải là false")
        if "ALL" not in ((ctx.get("capabilities") or {}).get("drop") or []):
            problems.append(f"{name}/{c['name']}: capabilities.drop phải có ALL")
    return problems


def test_m06_helm_namespace_scoped(capstone, prod):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = prod.deployed(budget)
    s = prod.site
    releases = json.loads(vm_sh(m, f"helm list -n {NAMESPACE} -o json", 60).stdout or "[]")
    found = next((r for r in releases if r.get("name") == RELEASE), {})
    assert found.get("status") == "deployed", f"Cần release Helm '{RELEASE}' deployed trong namespace {NAMESPACE}: {releases}"
    assert found.get("chart") == f"quillo-{VERSION}", f"Release phải từ chart quillo-{VERSION} của bundle: {found}"

    manifest = vm_sh(m, f"helm get manifest {RELEASE} -n {NAMESPACE}", 60)
    assert manifest.returncode == 0, manifest.stderr
    kinds = cluster_kinds(m)
    objects = [doc for doc in yaml.safe_load_all(manifest.stdout) if isinstance(doc, dict)]
    assert objects, "helm get manifest rỗng"
    scoped = [f"{o['kind']}/{o['metadata']['name']}" for o in objects if o.get("kind") in kinds]
    assert not scoped, f"Release tạo tài nguyên cluster-scoped (không có quyền cluster-admin): {scoped}"
    elsewhere = [f"{o['kind']}/{o['metadata']['name']}" for o in objects
                 if o.get("metadata", {}).get("namespace") not in (None, NAMESPACE)]
    assert not elsewhere, f"Release ghi vào namespace khác {NAMESPACE}: {elsewhere}"

    pods = release_pods(m)
    components = {p["metadata"]["labels"].get("app.kubernetes.io/component") for p in pods}
    assert {"api", "worker", "db", "llm", "embed"} <= components, f"Thiếu pod của release: có {sorted(components)}"
    problems, outside = [], []
    for pod in pods:
        problems += restricted_problems(pod)
        for c in containers(pod):
            res = c.get("resources") or {}
            lacking = [f"{kind}.{key}" for kind in ("requests", "limits") for key in ("cpu", "memory")
                       if key not in (res.get(kind) or {})]
            if lacking:
                problems.append(f"{pod['metadata']['name']}/{c['name']}: thiếu resources {', '.join(lacking)}")
            image = c["image"]
            if not image.startswith(f"{s.registry}/"):
                outside.append(image)
                continue
            repo, _, tag = image[len(s.registry) + 1:].rpartition(":")
            if tag not in registry_tags(s, repo):
                outside.append(f"{image} (registry nội bộ không có tag này)")
    assert not outside, f"Mọi image phải kéo từ registry nội bộ {s.registry} và có trong đó: {sorted(set(outside))}"
    assert not problems, "Pod/container chưa đạt yêu cầu:\n" + "\n".join(problems)
    after = vm_sh(m, STATE, 60).stdout
    assert after == prod.before, (f"default-deny, ResourceQuota, LimitRange hoặc nhãn PSA của namespace đã bị đổi\n"
                                  f"trước:\n{prod.before}\nsau:\n{after}")


def selects(selector: dict, labels: dict) -> bool:
    if any(labels.get(k) != v for k, v in (selector.get("matchLabels") or {}).items()):
        return False
    for expr in selector.get("matchExpressions") or []:
        key, op, values = expr["key"], expr["operator"], expr.get("values") or []
        if (op == "In" and labels.get(key) not in values) or (op == "NotIn" and labels.get(key) in values) \
                or (op == "Exists" and key not in labels) or (op == "DoesNotExist" and key in labels):
            return False
    return True


def open_ingress(m) -> list[str]:
    """Luật ingress mở db/llm/embed cho nguồn ngoài namespace (namespaceSelector, ipBlock) hay mọi nguồn (thiếu from)."""
    pods = {c: p for p in release_pods(m) if (c := p["metadata"]["labels"].get("app.kubernetes.io/component"))
            in GUARDED}
    found = []
    for policy in kjson(m, "get networkpolicy")["items"]:
        name, spec = policy["metadata"]["name"], policy["spec"]
        targets = [c for c, p in pods.items() if selects(spec.get("podSelector") or {}, p["metadata"]["labels"])]
        if not targets:
            continue
        for rule in spec.get("ingress") or []:
            peers = rule.get("from")
            if not peers:
                found.append(f"{name}: luật ingress không có 'from' mở {targets} cho mọi nguồn")
            for peer in peers or []:
                if "namespaceSelector" in peer or "ipBlock" in peer:
                    found.append(f"{name}: ingress của {targets} có {sorted(peer)} (nguồn ngoài namespace)")
    return found


def test_m06_networkpolicy_minimal(capstone, prod, tmp_path):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = prod.deployed(budget)
    loose = open_ingress(m)
    assert not loose, "NetworkPolicy mở db/llm/embed rộng hơn cần:\n" + "\n".join(loose)

    for target, port in GUARDED.items():
        done = kubectl(m, f"exec deploy/quillo-api -- python -c {shlex.quote(CONNECT)} quillo-{target} {port}", 30)
        assert done.returncode == 0, f"api không tới được quillo-{target}:{port}: {done.stdout}{done.stderr[-300:]}"
    worker = kubectl(m, f"exec deploy/quillo-worker -- python -c {shlex.quote(CONNECT)} quillo-llm 8080", 30)
    assert worker.returncode != 0, "worker kết nối được quillo-llm:8080 (worker không cần llm; chỉ api được gọi llm)"
    db_out = kubectl(m, "exec quillo-db-0 -- timeout 5 bash -c 'exec 3<>/dev/tcp/10.0.2.101/5000' "
                        "&& echo open || echo closed", 30).stdout
    assert "closed" in db_out, "Pod db mở được kết nối ra ngoài (10.0.2.101:5000); db không cần egress nào"

    (tmp_path / "probe.yaml").write_text(PROBE_YAML)
    m.put(tmp_path / "probe.yaml", "/tmp/grader-probe.yaml")
    try:
        made = kubectl(m, f"apply -f /tmp/grader-probe.yaml && kubectl -n {NAMESPACE} wait --for=condition=Ready "
                          f"pod/{PROBE} --timeout=60s", budget.cap(90, "tạo pod thử"))
        assert made.returncode == 0, f"Test không tạo được pod thử: {made.stdout}{made.stderr}"
        for target, port in GUARDED.items():
            ip = kubectl(m, f"get svc quillo-{target} -o jsonpath='{{.spec.clusterIP}}'").stdout.strip()
            probe = kubectl(m, f"exec {PROBE} -- nc -z -w 3 {ip} {port}", 30)
            assert probe.returncode != 0, (f"Pod thử (nhãn {PROBE_LABELS}) kết nối được quillo-{target}:{port}; "
                                           "chỉ thành phần cần mới được vào")
    finally:
        kubectl(m, "delete -f /tmp/grader-probe.yaml --ignore-not-found --wait=false", 60)
    after = vm_sh(m, STATE, 60).stdout
    assert after == prod.before, "default-deny, ResourceQuota, LimitRange hoặc nhãn PSA của namespace đã bị đổi"


def test_m06_healthz(capstone, prod):
    need_files(capstone, *DELIVERY)
    budget = Budget()
    m = prod.deployed(budget)
    port_forward(m)
    api = f"http://127.0.0.1:{m.port(PORT)}"
    try:
        health = requests.get(f"{api}/healthz", timeout=30)
    except requests.RequestException as error:
        pytest.fail(f"/healthz qua kubectl port-forward không trả lời: {error}\n{k8s_diagnostics(m)}")
    assert health.status_code == 200, f"/healthz trả {health.status_code}: {health.text[:300]}\n{k8s_diagnostics(m)}"
    assert health.json().get("version") == VERSION, f"/healthz phải báo version {VERSION}: {health.text[:200]}"

    auth = {"Authorization": f"Bearer {admin_token(m)}"}
    code = secrets.token_hex(3).upper()
    fee = 100 + secrets.randbelow(900)
    text = f"Hop dong dich vu phap ly so {code}: phi tu van {fee} trieu dong moi quy, thanh toan trong 30 ngay."
    up = requests.post(f"{api}/api/documents", headers=auth, files={"file": (f"hd-{code}.txt", text.encode())},
                       timeout=60)
    assert up.status_code == 201, f"POST /api/documents trả {up.status_code}: {up.text[:300]}"
    doc = up.json()["doc_id"]
    ask = requests.post(f"{api}/api/ask", headers=auth, timeout=budget.cap(ASK_TIMEOUT, "/api/ask"),
                        json={"question": f"Phi tu van cua hop dong so {code} la bao nhieu?", "top_k": 4})
    assert ask.status_code == 200, f"/api/ask trả {ask.status_code}: {ask.text[:300]}"
    cited = {c["doc_id"] for c in ask.json().get("citations", [])}
    assert doc in cited, f"/api/ask phải trích dẫn tài liệu vừa tải ({doc}), trích: {sorted(cited)}"
