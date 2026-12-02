"""Mixed or renamed code changes must not be reported as documentation-only."""

import json

import pytest


@pytest.mark.parametrize(
    "files,expected",
    [
        ([{"filename": "docs/index.md"}], "false"),
        ([{"filename": "src/aggregate.py"}, {"filename": "docs/index.md"}], "true"),
        ([{"filename": "poetry.lock"}], "true"),
        ([{"filename": "tests/workflows/test_changes.py"}], "true"),
        ([{"filename": "docs/old-code.md", "previous_filename": "src/old.py"}], "true"),
    ],
)
def test_test_selection(workflow_step, run_javascript, files, expected):
    step = workflow_step("tests.yml", "pytest", step_id="changes")
    result = run_javascript(
        step["with"]["script"],
        context={
            "eventName": "pull_request",
            "repo": {"owner": "gardenlinux", "repo": "docs"},
            "payload": {"pull_request": {"number": 1}},
        },
        files=files,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["outputs"]["tests"] == expected
