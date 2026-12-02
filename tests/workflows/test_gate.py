"""The docs gate must not turn failed or missing detection into success."""

import pytest


@pytest.mark.parametrize(
    "detect,changed,checks,expected",
    [
        ("failure", "", "skipped", 1),
        ("cancelled", "", "skipped", 1),
        ("success", "", "success", 1),
        ("success", "false", "skipped", 0),
        ("success", "true", "success", 0),
        ("success", "true", "failure", 1),
        ("success", "true", "skipped", 1),
    ],
)
def test_docs_gate(workflow_step, run_bash, detect, changed, checks, expected):
    step = workflow_step(
        "aggregated-repo-docs.yml", "docs-checks-gate", contains="DOCS_CHANGED"
    )
    result = run_bash(
        step["run"],
        env={"DETECT_RESULT": detect, "DOCS_CHANGED": changed, "DOCS_RESULT": checks},
    )
    assert result.returncode == expected, result.stderr
