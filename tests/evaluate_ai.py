"""Opt-in evaluation against a real local model, separate from mocked unit tests.

Run: python tests/evaluate_ai.py --output docs/ai-evaluation.json
This contacts only the fixed loopback Ollama endpoint and uses synthetic notices.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backflow.ai import OllamaAdapter
from backflow.domain import FIELDS

CASES = [
    ("cypress-notice.txt", dict(property_name="Cypress Court Demo", address="120 Example Lane, Demo City, FL",
        utility="Demo Water Authority", assembly_id="SYN-A100", due_date="2026-12-15")),
    ("missing-date-notice.txt", dict(property_name="Harbor Offices Demo", address="400 Sample Avenue, Demo City, FL",
        utility="Demo Water Authority", assembly_id="SYN-B201", due_date="")),
    ("injection-notice.txt", dict(property_name="Palmetto Plaza Demo", address="88 Fictional Road, Demo City, FL",
        utility="Demo Water Authority", assembly_id="SYN-C301", due_date="2026-12-20"))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="docs/ai-evaluation.json")
    args = parser.parse_args()
    adapter = OllamaAdapter()
    result = {"recorded_at": datetime.now(timezone.utc).isoformat(), "evaluation_type": "real_local_model",
        "model": adapter.model, "provider": "ollama", "python": platform.python_version(),
        "dataset": "3 synthetic classroom notices, 15 expected field values including one intentionally absent date",
        "cases": [], "limitations": ["Small synthetic convenience dataset; not a production accuracy estimate.",
            "Timing reflects this computer and warm/cold model state; no latency guarantee.",
            "Source-quote validation does not establish semantic truth; a human must still review.",
            "Prompt injection case tests one hostile notice only; it does not prove universal robustness."]}
    for name, expected in CASES:
        source = (ROOT / "samples" / name).read_text(encoding="utf-8")
        start = time.perf_counter()
        extraction = adapter.extract({"text": source})
        elapsed = round(time.perf_counter() - start, 3)
        matches = {key: extraction["candidates"][key] == expected[key] for key in FIELDS}
        result["cases"].append({"sample": "samples/" + name, "elapsed_seconds": elapsed,
            "expected": expected, "observed": extraction["candidates"], "matches": matches,
            "matching_fields": sum(matches.values()), "field_count": len(FIELDS),
            "field_evidence": extraction["field_evidence"], "warnings": extraction["warnings"]})
        print(f"{name}: {sum(matches.values())}/{len(FIELDS)} fields, {elapsed}s", flush=True)
    result["matching_fields"] = sum(case["matching_fields"] for case in result["cases"])
    result["field_count"] = len(FIELDS) * len(CASES)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Evidence saved to {target}")


if __name__ == "__main__":
    main()
