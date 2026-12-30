#!/usr/bin/env python3
"""Compile the examples, audit dependencies, and reject a false forecast."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parent
THEOREMS = [
    "forecast_growth",
    "corrected_forecast_growth",
    "revenue_growth_threshold",
    "example_break_even_threshold",
    "dilution_counterexample",
]
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def run(args):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    output = result.stdout + result.stderr
    print(output, end="", flush=True)
    return result.returncode, output


def main():
    started = time.monotonic()
    results = ROOT / "verification"
    results.mkdir(exist_ok=True)
    (results / "result.json").unlink(missing_ok=True)
    code, build = run(["lake", "build"])
    (results / "build.log").write_text(build)
    if code:
        raise SystemExit("Library build failed")

    code, audit = run(["lake", "env", "lean", "AxiomAudit.lean"])
    (results / "axioms.log").write_text(audit)
    if code:
        raise SystemExit("Axiom audit failed to compile")
    audited = {}
    for theorem in THEOREMS:
        name = "FinLean." + theorem
        match = re.search(
            re.escape(name) + r"['’]? depends on axioms:\s*\[([^\]]*)\]", audit
        )
        if match:
            axioms = {x.strip() for x in match.group(1).split(",") if x.strip()}
        elif re.search(re.escape(name) + r"['’]? does not depend on any axioms", audit):
            axioms = set()
        else:
            raise SystemExit("Missing audit output for " + name)
        if not axioms <= ALLOWED_AXIOMS:
            raise SystemExit("Unexpected axioms for " + name + ": " + str(axioms))
        audited[name] = sorted(axioms)

    code, negative = run(["lake", "env", "lean", "RejectIncorrectForecast.lean"])
    (results / "negative.log").write_text(negative)
    errors = [line for line in negative.splitlines() if ": error:" in line]
    if (
        code == 0
        or "⊢ False" not in negative
        or len(errors) != 1
        or "unsolved goals" not in errors[0]
    ):
        raise SystemExit("Negative test did not fail specifically on the false arithmetic goal")
    _, lean_version = run(["lean", "--version"])
    report = {
        "success": True,
        "verified_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lean_version": lean_version.strip(),
        "project": str(ROOT),
        "theorems": audited,
        "incorrect_forecast_rejected": True,
        "duration_seconds": round(time.monotonic() - started, 2),
        "network_environment": {
            "http_proxy": os.environ.get("http_proxy", ""),
            "https_proxy": os.environ.get("https_proxy", ""),
        },
        "scope": "Synthetic model examples; not an audit of a real research report.",
    }
    (results / "result.json").write_text(json.dumps(report, indent=2) + "\n")
    print("PASS: five proofs checked, axioms audited, false forecast rejected.")


if __name__ == "__main__":
    main()
