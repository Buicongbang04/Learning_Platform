import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "ext_configmap.py"


def test_values_extension_in_sync():
    generated = subprocess.run([sys.executable, str(TOOL), "values", str(ROOT / "extensions")], capture_output=True,
                               text=True, check=True).stdout
    assert generated == (ROOT / "deploy" / "values-extension.yaml").read_text(encoding="utf-8")


def test_rules_have_required_ids():
    sys.path.insert(0, str(ROOT / "extensions"))
    from clause_review._vendor import yaml

    rules = yaml.safe_load((ROOT / "extensions" / "clause_review" / "rules.yaml").read_text(encoding="utf-8"))["rules"]
    assert {"exclusivity", "termination-convenience", "non-compete", "liability-cap", "auto-renewal"} <= \
        {rule["id"] for rule in rules}
