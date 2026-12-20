import json
import os
import re
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

import pytest

import fdecloud
from testkit import Exercise

ex = Exercise(__file__)
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CAP = 5
ALLOWED_TYPES = {"google_compute_network", "google_compute_subnetwork", "google_compute_firewall", "google_compute_instance",
                 "google_service_account", "google_storage_bucket", "google_storage_bucket_iam_member"}
RESOURCE = re.compile(r'^\s*resource\s+"([^"]+)"', re.M)
SSH_TIMEOUT = 600
INSTALL_TIMEOUT = 1800


def staged(src: Path, tmp_path: Path, *graders: str) -> Path:
    work = tmp_path / "work"
    shutil.copytree(src, work, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfplan"))
    (work / "tests").mkdir(exist_ok=True)
    for name in graders:
        shutil.copy(FIXTURES / name, work / "tests" / name)
    return work


def test_offline_plan_types_and_secrets(tmp_path):
    site = ex.path("site")
    text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(site.rglob("*.tf")))
    assert 'resource "google_compute_instance"' in text, "chưa có google_compute_instance.app"
    extra = sorted(set(RESOURCE.findall(text)) - ALLOWED_TYPES)
    assert not extra, f"loại tài nguyên ngoài danh sách cho phép (không external IP, Cloud NAT, router): {extra}"
    assert "access_config" not in text, "không khai access_config: VM không có external IP"
    problems = fdecloud.static_check(staged(site, tmp_path, "grader.tftest.hcl"))
    problems += fdecloud.secret_problems(site)
    assert not problems, "\n".join(problems)


def test_live_install_over_iap(tmp_path):
    cloud = fdecloud.require_cloud("gcp", cap_usd=CAP)
    bundle = Path(os.environ.get("FDE_C2_BUNDLE_DIR", "")).expanduser()
    if not (bundle / "install.sh").is_file() or not list((bundle / "debs").glob("*.deb")):
        pytest.skip("Đặt FDE_C2_BUNDLE_DIR: bundle của capstone (M02) có install.sh, thêm debs/ chứa gói Docker cho Debian 12")
    project = cloud.env["GOOGLE_CLOUD_PROJECT"]
    env = dict(cloud.env)

    def gcloud(*args: str, timeout: float = 300) -> subprocess.CompletedProcess:
        return subprocess.run(["gcloud", *args, f"--project={project}"], env=env, capture_output=True, text=True,
                              timeout=timeout)

    archive = tmp_path / "bundle.tar"
    with tarfile.open(archive, "w") as tar:
        for path in sorted(bundle.iterdir()):
            tar.add(path, arcname=path.name)
    with fdecloud.live_stack(ex.path("site"), cloud, variables={"project": project}) as stack:
        stack.apply()
        out = stack.output()
        copied = gcloud("storage", "cp", str(archive), f"gs://{out['bundle_bucket']}/bundle.tar")
        assert copied.returncode == 0, copied.stderr
        script = " && ".join([
            "set -e", "rm -rf /opt/fde-bundle", "mkdir -p /opt/fde-bundle",
            f"gcloud storage cp gs://{out['bundle_bucket']}/bundle.tar /tmp/bundle.tar",
            "tar -xf /tmp/bundle.tar -C /opt/fde-bundle", "dpkg -i /opt/fde-bundle/debs/*.deb",
            "bash /opt/fde-bundle/install.sh", "sh /opt/fde-bundle/verify.sh",
        ])
        ssh = ["compute", "ssh", out["instance_name"], f"--zone={out['zone']}", "--tunnel-through-iap", "--quiet"]
        deadline = time.monotonic() + SSH_TIMEOUT
        while gcloud(*ssh, "--command=true", timeout=120).returncode != 0:
            if time.monotonic() > deadline:
                pytest.fail("không SSH qua IAP được: kiểm firewall 35.235.240.0/20, OS Login, roles/iap.tunnelResourceAccessor")
            time.sleep(20)
        installed = gcloud(*ssh, f"--command=sudo bash -c '{script}'", timeout=INSTALL_TIMEOUT)
        assert installed.returncode == 0, installed.stderr[-2000:]
        shown = gcloud("compute", "instances", "describe", out["instance_name"], f"--zone={out['zone']}", "--format=json")
        nic = json.loads(shown.stdout)["networkInterfaces"][0]
        assert not nic.get("accessConfigs"), "VM không được có external IP"
    assert not fdecloud.leftovers("gcp", run_id=cloud.run_id, project=project)
