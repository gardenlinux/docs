"""Fixtures for executing workflow snippets without a GitHub connection."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def workflow():
    def load(name):
        return yaml.load(
            (ROOT / ".github/workflows" / name).read_text(encoding="utf-8"),
            Loader=yaml.BaseLoader,
        )

    return load


@pytest.fixture
def workflow_step(workflow):
    def find(name, job, *, step_id=None, contains=None):
        for step in workflow(name)["jobs"][job]["steps"]:
            if step_id is not None and step.get("id") == step_id:
                return step
            script = step.get("run", step.get("with", {}).get("script", ""))
            if contains is not None and contains in script:
                return step
        pytest.fail(f"Workflow step not found: {name}/{job}")

    return find


@pytest.fixture
def executable():
    def find(name):
        path = shutil.which(name)
        if path is None:
            pytest.skip(f"{name} is needed for this workflow test")
        return path

    return find


@pytest.fixture
def run_bash(executable):
    bash = executable("bash")

    def run(script, *, env=None, cwd=ROOT):
        return subprocess.run(
            [bash, "-e", "-o", "pipefail", "-c", script],
            env={**os.environ, **(env or {})},
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=30,
        )

    return run


@pytest.fixture
def run_javascript(executable):
    node = executable("node")

    def run(script, *, env=None, cwd=ROOT, **inputs):
        return subprocess.run(
            [node, str(ROOT / "tests/fixtures/workflows/run-script.cjs")],
            input=json.dumps({"script": script, **inputs}),
            env={**os.environ, **(env or {})},
            cwd=cwd,
            text=True,
            capture_output=True,
            timeout=30,
        )

    return run


@pytest.fixture
def git_repo(tmp_path, executable):
    git = executable("git")

    def run(*args):
        return subprocess.check_output(
            [git, *args], cwd=tmp_path, text=True, stderr=subprocess.STDOUT
        ).strip()

    run("init")
    run("config", "user.name", "Workflow Test")
    run("config", "user.email", "workflow-test@example.test")
    run("config", "commit.gpgsign", "false")
    run("config", "core.hooksPath", str(tmp_path / "no-hooks"))
    return tmp_path, run
