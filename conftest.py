"""Build the runner once against the student's code.

    pytest --code ../my-btl          # folder with Algo.h/.cpp, PathNode.h/.cpp
    CODE=../my-btl pytest            # same, via environment
"""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent


def pytest_addoption(parser):
    parser.addoption("--code", default=os.environ.get("CODE", "."),
                     help="folder containing Algo.h, Algo.cpp, PathNode.h, PathNode.cpp")


def build_runner(code_dir, out):
    code = Path(code_dir).resolve()
    for f in ("Algo.h", "Algo.cpp", "PathNode.h", "PathNode.cpp"):
        if not (code / f).exists():
            raise FileNotFoundError(f"{code / f} not found (use --code <folder>)")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["g++", "-std=c++17", "-O2", f"-I{code}", str(ROOT / "harness" / "runner.cpp"),
           str(code / "Algo.cpp"), str(code / "PathNode.cpp"), "-o", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("compile failed:\n" + r.stderr)
    return out


@pytest.fixture(scope="session")
def runner(pytestconfig):
    # one binary per xdist worker: rebuilding a file another worker is running gets it killed on macOS
    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    try:
        return build_runner(pytestconfig.getoption("code"), ROOT / "build" / f"runner_{worker}")
    except (FileNotFoundError, RuntimeError) as e:
        pytest.exit(str(e), returncode=2)
