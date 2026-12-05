"""Đóng gói extension quillo thành một ConfigMap (Python chuẩn, chạy được cả trên laptop lẫn jump host).

Khoá của ConfigMap không chứa `/`, nên mỗi tệp `extensions/<gói>/<đường dẫn>` thành khoá `<gói>--<đường--dẫn>` và
`extensions.items` của chart dựng lại cây thư mục trong pod.

    python3 tools/ext_configmap.py values extensions > deploy/values-extension.yaml
    python3 tools/ext_configmap.py check extensions deploy/values-extension.yaml
    python3 tools/ext_configmap.py manifest extensions deploy/values-extension.yaml
"""

import base64
import json
import os
import re
import sys

HEADER = ("# Extension của khách nạp từ ConfigMap (không sửa mã quillo). Sinh bằng:\n"
          "#   python3 tools/ext_configmap.py values extensions > deploy/values-extension.yaml\n"
          "# Thêm/xoá tệp trong extensions/ thì sinh lại; installer từ chối khi tệp này lệch với extensions/.\n")
ITEM = re.compile(r"^\s*- \{key: (\S+), path: (\S+)\}\s*$")


def files(root: str) -> dict[str, bytes]:
    found = {}
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(names):
            if name.endswith(".pyc"):
                continue
            path = os.path.join(base, name)
            if os.path.islink(path):
                raise SystemExit(f"ext_configmap: {path} là symlink")
            with open(path, "rb") as handle:
                found[os.path.relpath(path, root).replace(os.sep, "/")] = handle.read()
    return found


def key(rel: str) -> str:
    return rel.replace("/", "--")


def modules(root: str) -> list[str]:
    return sorted(d for d in os.listdir(root) if os.path.isfile(os.path.join(root, d, "__init__.py")))


def values(root: str) -> str:
    lines = [HEADER.rstrip("\n"), "extensions:", "  configMap: quillo-extensions",
             f"  modules: [{', '.join(modules(root))}]", "  items:"]
    lines += [f"    - {{key: {key(rel)}, path: {rel}}}" for rel in sorted(files(root))]
    return "\n".join(lines) + "\n"


def parse(path: str) -> tuple[str, list[str], dict[str, str]]:
    text = open(path, encoding="utf-8").read()
    name = re.search(r"^\s*configMap: (\S+)\s*$", text, re.M)
    mods = re.search(r"^\s*modules: \[(.*)\]\s*$", text, re.M)
    items = dict(m.groups() for m in map(ITEM.match, text.splitlines()) if m)
    if not name or not mods or not items:
        raise SystemExit(f"ext_configmap: {path} thiếu configMap, modules hay items")
    return name.group(1), [m.strip() for m in mods.group(1).split(",") if m.strip()], items


def problems(root: str, path: str) -> list[str]:
    _, mods, items = parse(path)
    found = files(root)
    wanted = {key(rel): rel for rel in found}
    out = [f"thiếu trong values: {rel}" for k, rel in sorted(wanted.items()) if items.get(k) != rel]
    out += [f"values có tệp không tồn tại: {rel}" for k, rel in sorted(items.items()) if k not in wanted]
    out += [f"module {m} không có trong {root}" for m in mods if m not in modules(root)]
    return out


def manifest(root: str, path: str) -> dict:
    name, _, _ = parse(path)
    data, binary = {}, {}
    for rel, content in sorted(files(root).items()):
        try:
            data[key(rel)] = content.decode("utf-8")
        except UnicodeDecodeError:
            binary[key(rel)] = base64.b64encode(content).decode()
    cm = {"apiVersion": "v1", "kind": "ConfigMap",
          "metadata": {"name": name, "labels": {"app.kubernetes.io/instance": "quillo",
                                                "app.kubernetes.io/component": "extensions",
                                                "app.kubernetes.io/managed-by": "fde-deploy"}},
          "data": data}
    if binary:
        cm["binaryData"] = binary
    return cm


def main(argv: list[str]) -> int:
    if len(argv) >= 3 and argv[1] == "values":
        sys.stdout.write(values(argv[2]))
        return 0
    if len(argv) == 4 and argv[1] in ("check", "manifest"):
        found = problems(argv[2], argv[3])
        if found:
            print("ext_configmap: " + "; ".join(found), file=sys.stderr)
            return 1
        if argv[1] == "manifest":
            json.dump(manifest(argv[2], argv[3]), sys.stdout)
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
