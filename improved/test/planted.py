"""Planted errors: each must fail the main test (19 of 19 points) or another check; the clean run must pass.

Usage: python3 test/planted.py <inputs folder> <out folder>
"""
import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
runner = os.path.join(here, "..", "code", "run_all.py")
inputs, out = sys.argv[1], sys.argv[2]

cases = [
    ("clean run (frozen choices)", [], True),
    ("planted: score_2025 in place of score_2023", ["--score-col", "score_2025"], False),
    ("planted: wrong ISCO code for Journalists (2642 -> 2643)", ["--recode", "2642=2643"], False),
    ("planted: population SD in place of sample SD", ["--ddof", "0"], False),
    ("planted (second check): last task of Journalists dropped", ["--drop-task", "2642"], False),
    ("planted (second check): neighbouring ISCO code for Musicians (2652 -> 2653)", ["--recode", "2652=2653"], False),
]
lines, bad = [], 0
for name, args, should_pass in cases:
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run([sys.executable, "-I", runner, inputs, here, tmp] + args, capture_output=True, text=True)
        checks = open(os.path.join(tmp, "checks.txt")).read().splitlines() if os.path.exists(os.path.join(tmp, "checks.txt")) else []
    failed = [c.split("\t")[0] for c in checks if "\tFAILED\t" in c and not c.startswith("Figure 3 point")]
    main = next((c.split("\t")[2] for c in checks if c.startswith("MAIN")), "no result")
    passed = p.returncode == 0
    ok = passed == should_pass
    bad += not ok
    lines.append(f"{name}\texit {p.returncode}\tmain {main}\tfailed checks: {'; '.join(failed) or 'none'}\t"
                 f"{'as expected' if ok else 'NOT AS EXPECTED'}")
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "planted.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
sys.exit(1 if bad else 0)
