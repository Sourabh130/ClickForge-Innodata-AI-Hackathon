"""Automated grading script for Harbor v0.25.x and Innodata evaluation."""

import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_junit_xml(xml_path: str | Path) -> tuple[int, int, int]:
    """Parse JUnit XML returning (total, passed, failed_or_error)."""
    p = Path(xml_path)
    if not p.exists():
        return 0, 0, 0
    try:
        tree = ET.parse(p)
        root = tree.getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        if suite is None:
            # Maybe testcase children directly under testsuites
            cases = root.findall(".//testcase")
            total = len(cases)
            failed = len([c for c in cases if c.find("failure") is not None or c.find("error") is not None])
            passed = total - failed
            return total, passed, failed

        total = int(suite.attrib.get("tests", 0))
        failures = int(suite.attrib.get("failures", 0))
        errors = int(suite.attrib.get("errors", 0))
        failed = failures + errors
        passed = max(0, total - failed)
        return total, passed, failed
    except Exception as e:
        print(f"Error parsing {xml_path}: {e}", file=sys.stderr)
        return 0, 0, 0


def main() -> int:
    # Harbor mounts /tests and /workspace (or runs from repo root)
    script_dir = Path(__file__).resolve().parent
    workspace = Path(os.environ.get("WORKSPACE_DIR", "/workspace"))
    if not workspace.exists():
        workspace = Path.cwd()

    # Determine logs directory
    default_logs = Path("/logs/verifier")
    logs_dir = Path(os.environ.get("VERIFIER_LOGS_DIR", str(default_logs)))
    try:
        logs_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        logs_dir = workspace / "logs" / "verifier"
        logs_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy feature test file into workspace/tests/
    feature_test_file = None
    for f in script_dir.glob("test_feature_*.py"):
        feature_test_file = f
        break

    if feature_test_file and feature_test_file.exists():
        dest_tests = workspace / "tests"
        dest_tests.mkdir(parents=True, exist_ok=True)
        shutil.copy2(feature_test_file, dest_tests / feature_test_file.name)

    # Load node ID lists
    fail_to_pass_file = script_dir / "fail_to_pass.json"
    pass_to_pass_file = script_dir / "pass_to_pass.json"

    fail_to_pass = []
    if fail_to_pass_file.exists():
        fail_to_pass = json.loads(fail_to_pass_file.read_text(encoding="utf-8"))

    pass_to_pass = []
    if pass_to_pass_file.exists():
        pass_to_pass = json.loads(pass_to_pass_file.read_text(encoding="utf-8"))

    tmp_dir = Path("/tmp") if Path("/tmp").exists() else workspace / ".tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    reg_xml = tmp_dir / "regression.xml"
    feat_xml = tmp_dir / "feature.xml"

    # Run pass_to_pass regression tests
    reg_cmd = [sys.executable, "-m", "pytest", *pass_to_pass, f"--junitxml={reg_xml}"]
    subprocess.run(reg_cmd, cwd=str(workspace), capture_output=True, text=True)

    # Run fail_to_pass feature tests
    feat_cmd = [sys.executable, "-m", "pytest", *fail_to_pass, f"--junitxml={feat_xml}"]
    subprocess.run(feat_cmd, cwd=str(workspace), capture_output=True, text=True)

    # Parse outcomes
    reg_total, reg_passed, reg_failed = parse_junit_xml(reg_xml)
    feat_total, feat_passed, feat_failed = parse_junit_xml(feat_xml)

    # Official Innodata Reward Formula:
    # If ANY regression test fails or errors -> reward = 0.0
    # Else if ALL feature tests pass -> reward = 1.0
    # Else -> reward = round(passed_feature_tests / total_feature_tests, 4)
    if reg_failed > 0:
        reward = 0.0
        reason = f"Regression failure: {reg_failed}/{reg_total} regression tests failed."
    elif feat_total > 0 and feat_passed == feat_total:
        reward = 1.0
        reason = f"All feature tests passed: {feat_passed}/{feat_total}."
    elif feat_total > 0:
        reward = round(feat_passed / feat_total, 4)
        reason = f"Partial feature pass: {feat_passed}/{feat_total}."
    else:
        reward = 0.0
        reason = "No feature tests were executed."

    # Write reward outputs
    reward_text_file = logs_dir / "reward.txt"
    reward_json_file = logs_dir / "reward.json"
    details_json_file = logs_dir / "details.json"

    reward_text_file.write_text(f"{reward:.4f}\n", encoding="utf-8")
    reward_json_file.write_text(json.dumps({"reward": reward}), encoding="utf-8")

    details = {
        "reward": reward,
        "reason": reason,
        "regression": {
            "total": reg_total,
            "passed": reg_passed,
            "failed": reg_failed,
        },
        "feature": {
            "total": feat_total,
            "passed": feat_passed,
            "failed": feat_failed,
        },
    }
    details_json_file.write_text(json.dumps(details, indent=2), encoding="utf-8")

    print(f"Grading finished. Reward: {reward:.4f} ({reason})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
