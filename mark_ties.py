"""Mark cases whose exact output depends on the tie-break rule (maintainer only).

    python3 mark_ties.py --variant <code dir> --variant <code dir> ...

Each variant is a correct solution with a different rule for equal f
(e.g. smallest node id, FIFO, LIFO). A case whose output differs from
tests/output for any variant gets "tie_sensitive": true in cases.json.
"""
import argparse
import json
import subprocess

from conftest import ROOT, build_runner

ap = argparse.ArgumentParser()
ap.add_argument("--variant", action="append", required=True)
args = ap.parse_args()
path = ROOT / "tests" / "cases.json"
cases = json.loads(path.read_text())
sensitive = set()
for k, v in enumerate(args.variant):
    runner = build_runner(v, ROOT / "build" / f"tie_runner_{k}")
    for c in cases:
        inp = (ROOT / "tests" / "input" / f"task{c['task']}" / f"{c['id']}.txt").read_text()
        want = (ROOT / "tests" / "output" / f"task{c['task']}" / f"{c['id']}.txt").read_text()
        out = subprocess.run([str(runner)], input=inp, capture_output=True, text=True, timeout=10).stdout
        if out != want:
            sensitive.add(c["id"])
for c in cases:
    c["tie_sensitive"] = c["id"] in sensitive
path.write_text(json.dumps(cases, indent=1, ensure_ascii=False))
print(f"{len(sensitive)} tie-sensitive cases:", " ".join(sorted(sensitive)))
