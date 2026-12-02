"""Old revisions and notifications sent before a merge cannot rewrite locks."""

import json

import pytest


@pytest.mark.parametrize(
    "source,expected",
    [
        (
            {
                "state": "open",
                "merged": False,
                "head": {"sha": "a" * 40, "ref": "feature/docs"},
            },
            "true",
        ),
        (
            {
                "state": "open",
                "merged": False,
                "head": {"sha": "b" * 40, "ref": "feature/docs"},
            },
            "false",
        ),
        (
            {
                "state": "closed",
                "merged": True,
                "merge_commit_sha": "a" * 40,
                "base": {"ref": "main"},
            },
            "false",
        ),
    ],
)
def test_stale_notification(workflow_step, run_javascript, source, expected):
    step = workflow_step("docs-pr.yml", "create-pr", step_id="source")
    result = run_javascript(
        step["with"]["script"],
        source=source,
        context={"repo": {"owner": "gardenlinux"}},
        env={
            "DOCS_PAYLOAD": json.dumps(
                {
                    "repo": "gardenlinux",
                    "pr_number": "1",
                    "commit_sha": "a" * 40,
                    "ref": "feature/docs",
                    "event": "pr_success",
                }
            )
        },
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["outputs"]["current"] == expected
