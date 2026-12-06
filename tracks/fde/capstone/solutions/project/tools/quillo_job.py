"""Phần chung của các job chạy trên jump host (nối trước script job bằng `tools/remote.py`): kubectl của user `fde`,
token quản trị đọc từ Secret của release, port-forward tạm tới `svc/<release>-api`, HTTP bằng thư viện chuẩn.
Không ghi tệp nào, không in secret."""

import base64
import json
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

NAMESPACE = INPUT.get("namespace") or "quillo"
RELEASE = INPUT.get("release") or "quillo"


def kubectl(*args, stdin=None, timeout=60):
    done = subprocess.run(["kubectl", "-n", NAMESPACE, *args], input=stdin, capture_output=True, text=True,
                          timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(f"kubectl {args[0]} lỗi: {done.stderr.strip()[-300:]}")
    return done.stdout


def secret_value(name, key):
    raw = kubectl("get", "secret", name, "-o", "jsonpath={.data." + key.replace(".", "\\.") + "}")
    if not raw:
        raise RuntimeError(f"Secret {name} không có khoá {key}")
    return base64.b64decode(raw).decode()


def admin_token():
    spec = json.loads(kubectl("get", "deployment", f"{RELEASE}-api", "-o", "json"))["spec"]["template"]["spec"]
    for container in spec["containers"]:
        for env in container.get("env") or []:
            ref = (env.get("valueFrom") or {}).get("secretKeyRef")
            if env.get("name") == "QUILLO_ADMIN_TOKEN" and ref:
                return secret_value(ref["name"], ref["key"])
    raise RuntimeError(f"Deployment {RELEASE}-api không lấy QUILLO_ADMIN_TOKEN từ Secret")


class PortForward:
    """`kubectl port-forward svc/<release>-api` trên một cổng trống của 127.0.0.1, dừng khi ra khỏi `with`."""

    def __enter__(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            self.port = probe.getsockname()[1]
        self.proc = subprocess.Popen(["kubectl", "-n", NAMESPACE, "port-forward", "--address", "127.0.0.1",
                                      f"svc/{RELEASE}-api", f"{self.port}:8080"], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True)
        line = self.proc.stdout.readline()
        if "Forwarding" not in line:
            self.proc.kill()
            raise RuntimeError(f"kubectl port-forward không chạy: {line.strip()}")
        self.url = f"http://127.0.0.1:{self.port}"
        return self

    def __exit__(self, *exc):
        self.proc.terminate()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def request(method, url, token=None, body=None, headers=None, timeout=120):
    """(mã HTTP, thân đã giải JSON nếu được, thời gian giây). Lỗi kết nối trả mã 0."""
    headers = dict(headers or {})
    if token:
        headers["Authorization"] = "Bearer " + token
    data = body
    if isinstance(body, (dict, list)):
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    started = time.monotonic()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    except (urllib.error.URLError, OSError) as error:
        return 0, {"error": type(error).__name__}, time.monotonic() - started
    try:
        parsed = json.loads(raw.decode() or "null")
    except ValueError:
        parsed = raw.decode(errors="replace")
    return status, parsed, time.monotonic() - started


def upload(url, token, filename, content, folder):
    boundary = uuid.uuid4().hex
    parts = [f"--{boundary}\r\nContent-Disposition: form-data; name=\"folder\"\r\n\r\n{folder}\r\n".encode(),
             f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
             "Content-Type: text/plain\r\n\r\n".encode() + content.encode() + b"\r\n",
             f"--{boundary}--\r\n".encode()]
    body = b"".join(parts)
    return request("POST", url + "/api/documents", token, body,
                   {"Content-Type": f"multipart/form-data; boundary={boundary}", "Content-Length": str(len(body))})


def password_token(issuer, client_id, client_secret, user, password):
    form = urllib.parse.urlencode({"grant_type": "password", "client_id": client_id, "client_secret": client_secret,
                                   "username": user, "password": password, "scope": "openid"}).encode()
    status, body, _ = request("POST", issuer.rstrip("/") + "/protocol/openid-connect/token", body=form,
                              headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)
    if status != 200 or not isinstance(body, dict) or "access_token" not in body:
        raise RuntimeError(f"IdP không cấp token cho {user} (HTTP {status})")
    return body["access_token"]


def psql(sql, **variables):
    """Chạy `sql` qua stdin để psql thay biến `:'tên'` bằng giá trị đã quote đúng (giá trị không bao giờ ghép vào SQL)."""
    names = [arg for key, value in sorted(variables.items()) for arg in ("-v", f"{key}={value}")]
    return kubectl("exec", "-i", f"statefulset/{RELEASE}-db", "--", "psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1",
                   *names, "-U", "quillo", "-d", "quillo", stdin=sql + "\n", timeout=60)
