"""Build the runner against the student's code.

    pytest -n 8 --code=../my-btl     # folder with Algo.h/.cpp, PathNode.h/.cpp
    CODE=../my-btl pytest            # same, via environment
"""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
FILES = ("Algo.h", "Algo.cpp", "PathNode.h", "PathNode.cpp")


def pytest_addoption(parser):
    parser.addoption("--code", default=os.environ.get("CODE", "."),
                     help="folder containing Algo.h, Algo.cpp, PathNode.h, PathNode.cpp")


def code_dir(config):
    # zsh/bash do not expand "~" in "--code=~/x", so do it here
    return Path(os.path.expanduser(config.getoption("code"))).resolve()


def build_runner(code, out):
    code = Path(os.path.expanduser(str(code))).resolve()
    missing = [f for f in FILES if not (code / f).exists()]
    if missing:
        raise FileNotFoundError(f"{code}: missing {', '.join(missing)} (use --code=<folder>)")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["g++", "-std=c++17", "-O2", f"-I{code}", str(ROOT / "harness" / "runner.cpp"),
           str(code / "Algo.cpp"), str(code / "PathNode.cpp"), "-o", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("compile failed:\n" + r.stderr)
    return out


def pytest_configure(config):
    # Check once in the main process, before xdist starts workers,
    # so a wrong path or a compile error is reported clearly.
    if os.environ.get("PYTEST_XDIST_WORKER") or config.option.help or config.option.collectonly:
        return
    try:
        build_runner(code_dir(config), ROOT / "build" / "runner_check")
    except (FileNotFoundError, RuntimeError) as e:
        raise pytest.UsageError(str(e))


@pytest.fixture(scope="session")
def runner(pytestconfig):
    # one binary per xdist worker: rebuilding a file another worker is running gets it killed on macOS
    worker = os.environ.get("PYTEST_XDIST_WORKER", "main")
    return build_runner(code_dir(pytestconfig), ROOT / "build" / f"runner_{worker}")
