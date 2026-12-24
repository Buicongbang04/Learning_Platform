"""Chạy trong máy ảo: nhận lệnh của bộ chấm qua cổng virtio-serial và chuyển yêu cầu của phòng tập ra ngoài. Không cần mạng."""

import base64
import json
import os
import subprocess
import threading
import time

HOME = "/home/hoc"
LOCK = threading.Lock()


def open_port(name):
    path = f"/dev/virtio-ports/{name}"
    while not os.path.exists(path):
        time.sleep(0.05)
    return os.open(path, os.O_RDWR)


def send(port, data):
    while data:
        data = data[os.write(port, data) :]


def lines(fd):
    pending = b""
    while True:
        chunk = os.read(fd, 65536)
        if not chunk:
            time.sleep(0.05)
            continue
        pending += chunk
        *whole, pending = pending.split(b"\n")
        yield from whole


def serve(port, call):
    command = ["bash", "-c", call["script"], "bash", *call["args"]]
    if call["user"] != "root":
        command = ["runuser", "-u", call["user"], "--", *command]
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": HOME, "LANG": "C.UTF-8"}
    where = HOME if os.path.isdir(HOME) else "/"
    done = subprocess.run(command, input=base64.b64decode(call["stdin"]), capture_output=True, cwd=where, env=env)
    answer = {"id": call["id"], "code": done.returncode}
    answer |= {"out": base64.b64encode(done.stdout).decode(), "err": base64.b64encode(done.stderr).decode()}
    with LOCK:
        send(port, json.dumps(answer).encode() + b"\n")


def forward():
    port = open_port("lab.request")
    fifo = os.open("/run/lab/request", os.O_RDWR)
    while True:
        send(port, os.read(fifo, 65536))


def main():
    os.makedirs("/run/lab/replies", exist_ok=True)
    os.chmod("/run/lab/replies", 0o777)
    if not os.path.exists("/run/lab/request"):
        os.mkfifo("/run/lab/request")
    os.chmod("/run/lab/request", 0o622)
    threading.Thread(target=forward, daemon=True).start()
    port = open_port("lab.rpc")
    send(port, b'\n{"hello": 1}\n')
    for line in lines(port):
        try:
            call = json.loads(line)
        except ValueError:
            continue
        threading.Thread(target=serve, args=(port, call), daemon=True).start()


main()
