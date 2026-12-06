"""Write tests/output/taskN/*.txt by running a reference solution (maintainer only).

    python3 make_expected.py --ref <folder with reference Algo/PathNode>
"""
import argparse
import json
import subprocess
from pathlib import Path

from conftest import ROOT, build_runner

ap = argparse.ArgumentParser()
ap.add_argument("--ref", required=True)
args = ap.parse_args()
runner = build_runner(args.ref, ROOT / "build" / "ref_runner")
cases = json.loads((ROOT / "tests" / "cases.json").read_text())
for c in cases:
    src = ROOT / "tests" / "input" / f"task{c['task']}" / f"{c['id']}.txt"
    dst = ROOT / "tests" / "output" / f"task{c['task']}" / f"{c['id']}.txt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run([str(runner)], input=src.read_text(),
                         capture_output=True, text=True, check=True, timeout=10).stdout
    dst.write_text(out)
print(f"wrote {len(cases)} output files")
