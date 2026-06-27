#!/usr/bin/env python3
"""Run eval cases for oss-bootstrap skill.

For each case in evals.json:
  1. Create a fresh temp directory
  2. Run apply.sh with the case's placeholders as env vars
  3. Run all expectations against the rendered output
  4. Record pass/fail per expectation

Outputs:
  - JSON results to eval/results/<timestamp>.json
  - Human-readable summary to stdout
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from assertions import evaluate_expectation  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent
APPLY_SH = SKILL_ROOT / "apply.sh"
EVALS_JSON = Path(__file__).resolve().parent / "evals.json"
RESULTS_DIR = Path(__file__).resolve().parent / "results"


def run_apply(placeholders: dict, target: Path) -> tuple[bool, str]:
    """Run apply.sh with given placeholders. Returns (success, output)."""
    env = os.environ.copy()
    env.update(placeholders)
    try:
        result = subprocess.run(
            ["bash", str(APPLY_SH), str(target)],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        success = result.returncode == 0
        output = result.stdout + ("\n---STDERR---\n" + result.stderr if result.stderr else "")
        return success, output
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT after 30s"
    except Exception as e:
        return False, f"EXCEPTION: {e}"


def run_case(case: dict) -> dict:
    """Run a single eval case. Returns result dict."""
    case_id = case["id"]
    case_name = case["name"]
    placeholders = case["placeholders"]
    expectations = case["expectations"]

    print(f"\n[T{case_id}] {case_name}: {case.get('description', '')}")

    target = Path(tempfile.mkdtemp(prefix=f"oss-eval-T{case_id}-"))
    try:
        apply_ok, apply_output = run_apply(placeholders, target)
        if not apply_ok:
            return {
                "id": case_id,
                "name": case_name,
                "apply_success": False,
                "apply_output": apply_output[:500],
                "expectations_passed": 0,
                "expectations_total": len(expectations),
                "expectation_results": [],
                "verdict": "APPLY_FAILED",
            }

        results = []
        passed = 0
        for exp in expectations:
            ok, msg = evaluate_expectation(target, placeholders, exp)
            results.append({"expectation": exp, "passed": ok, "message": msg})
            if ok:
                passed += 1
            symbol = "PASS" if ok else "FAIL"
            print(f"  {symbol}: {exp}")
            if not ok:
                print(f"        -> {msg}")

        verdict = "PASS" if passed == len(expectations) else "PARTIAL"
        return {
            "id": case_id,
            "name": case_name,
            "apply_success": True,
            "apply_output": apply_output[:200],
            "expectations_passed": passed,
            "expectations_total": len(expectations),
            "expectation_results": results,
            "verdict": verdict,
        }
    finally:
        shutil.rmtree(target, ignore_errors=True)


def main():
    if not EVALS_JSON.exists():
        print(f"ERROR: {EVALS_JSON} not found", file=sys.stderr)
        return 1

    cases = json.loads(EVALS_JSON.read_text())
    evals = cases["evals"]

    RESULTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    result_file = RESULTS_DIR / f"{timestamp}.json"

    print(f"Running {len(evals)} eval cases...")
    print(f"Skill root: {SKILL_ROOT}")
    print(f"Apply script: {APPLY_SH}")

    case_results = []
    for case in evals:
        case_results.append(run_case(case))

    total = len(case_results)
    full_pass = sum(1 for c in case_results if c["verdict"] == "PASS")
    partial = sum(1 for c in case_results if c["verdict"] == "PARTIAL")
    failed = sum(1 for c in case_results if c["verdict"] == "APPLY_FAILED")
    total_expectations = sum(c["expectations_total"] for c in case_results)
    passed_expectations = sum(c["expectations_passed"] for c in case_results)

    summary = {
        "timestamp": timestamp,
        "skill_name": cases.get("skill_name", "oss-bootstrap"),
        "total_cases": total,
        "cases_fully_passed": full_pass,
        "cases_partial": partial,
        "cases_apply_failed": failed,
        "expectations_passed": passed_expectations,
        "expectations_total": total_expectations,
        "expectation_pass_rate": round(passed_expectations / total_expectations, 4) if total_expectations else 0,
        "cases": case_results,
    }

    result_file.write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print(f"{'=' * 60}")
    print(f"Cases: {full_pass}/{total} fully passed, {partial} partial, {failed} apply-failed")
    print(f"Expectations: {passed_expectations}/{total_expectations} passed ({summary['expectation_pass_rate']*100:.1f}%)")
    print(f"Results written to: {result_file}")

    return 0 if full_pass == total else 1


if __name__ == "__main__":
    sys.exit(main())
