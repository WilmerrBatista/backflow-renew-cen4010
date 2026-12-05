"""Run the automated suite and retain machine-readable outcomes."""
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import platform
import sys
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def startTest(self, test):
        self.started = time.perf_counter()
        super().startTest(test)

    def addSuccess(self, test):
        self.records.append({"test": test.id(), "outcome": "passed", "elapsed_seconds": round(time.perf_counter() - self.started, 4)})
        super().addSuccess(test)

    def addFailure(self, test, err):
        self.records.append({"test": test.id(), "outcome": "failed"})
        super().addFailure(test, err)

    def addError(self, test, err):
        self.records.append({"test": test.id(), "outcome": "error"})
        super().addError(test, err)


def main():
    parser = argparse.ArgumentParser(description="Run checks without overwriting historical evidence")
    parser.add_argument("--output", default="docs/validation-latest.json")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    report = {"recorded_at": datetime.now(timezone.utc).isoformat(), "command": "python tests/run_validation.py --output " + args.output,
        "python": platform.python_version(), "platform": platform.system(), "tests_run": result.testsRun,
        "passed": len([r for r in result.records if r["outcome"] == "passed"]),
        "failures": len(result.failures), "errors": len(result.errors), "tests": result.records,
        "scope": "Automated workflow, readiness, persistence, HTTP and AI-output validation tests. AI generation is mocked in automated AI tests.",
        "separate_real_model_evidence": "docs/ai-evaluation.json",
        "limitations": ["No external utility, payment, tester credential, gauge calibration or production identity integration.",
            "Automated checks do not establish regulatory compliance or production readiness.",
            "Browser interaction checks, if retained, are separately documented."]}
    destination = Path(args.output)
    if not destination.is_absolute():
        destination = ROOT / destination
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
