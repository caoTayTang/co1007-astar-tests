"""Two tests per case:
  test_valid  independent check: path legal, g/h/f/pSafe follow the formulas,
              optimal whenever h never overestimates. Any correct solution passes.
  test_exact  output identical to tests/output/taskN/<id>.txt (a solution that passed
              every LMS CodeRunner test). A failure here with test_valid passing
              usually means a different convention.
              Cases marked tie_sensitive in cases.json have several equally cheap
              paths, and the printed one depends on the tie-break rule, which the
              assignment does not fix. There a different but valid optimal path is
              reported as xfail ("x"), not as a failure.
"""
import functools
import json
import subprocess
from pathlib import Path

import pytest

import checks

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "tests" / "cases.json").read_text())
IDS = [c["id"] for c in CASES]


@functools.lru_cache(maxsize=None)
def run(runner, cid, task):
    inp = (ROOT / "tests" / "input" / f"task{task}" / f"{cid}.txt").read_text()
    r = subprocess.run([str(runner)], input=inp, capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, f"runner crashed (exit {r.returncode}):\n{r.stderr}"
    return inp, r.stdout


def label(c):
    return f"{c['id']} [{c['kind']}] {c['desc']}"


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_valid(runner, case):
    inp, out = run(runner, case["id"], case["task"])
    try:
        checks.check(case["task"], inp, out)
    except AssertionError as e:
        pytest.fail(f"{label(case)}\n{e}\n--- your output ---\n{out}", pytrace=False)


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_exact(runner, case):
    inp, out = run(runner, case["id"], case["task"])
    want = (ROOT / "tests" / "output" / f"task{case['task']}" / f"{case['id']}.txt").read_text()
    if out == want:
        return
    if case.get("tie_sensitive"):
        try:
            checks.check(case["task"], inp, out)
        except AssertionError:
            pass  # wrong, not just a different tie-break: fall through to fail
        else:
            pytest.xfail("tie-break: several equally cheap paths, yours is valid and optimal")
    pytest.fail(f"{label(case)}\n--- expected ---\n{want}--- got ---\n{out}", pytrace=False)
