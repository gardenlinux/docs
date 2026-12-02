"""Existing PRs request a draft transition only when their state changes."""

import json

import pytest


@pytest.mark.parametrize(
    "draft,event,mutation",
    [
        (True, "merged", "markPullRequestReadyForReview"),
        (False, "pr_success", "convertPullRequestToDraft"),
        (True, "pr_success", None),
        (False, "merged", None),
    ],
)
def test_draft_transition(workflow_step, run_javascript, draft, event, mutation):
    step = workflow_step("docs-pr.yml", "create-pr", step_id="docs_pr")
    result = run_javascript(
        step["with"]["script"],
        context={"repo": {"owner": "gardenlinux", "repo": "docs"}},
        prs=[{"number": 12, "node_id": "PR_node", "draft": draft, "html_url": "url"}],
        env={
            "DOCS_PAYLOAD": json.dumps(
                {
                    "repo": "gardenlinux",
                    "pr_number": "123",
                    "commit_sha": "a" * 40,
                    "event": event,
                }
            )
        },
    )
    assert result.returncode == 0, result.stderr
    calls = json.loads(result.stdout)["calls"]
    updates = [call for call in calls if call["method"] == "update"]
    assert len(updates) == 1
    assert "draft" not in updates[0]["args"]
    transitions = [call for call in calls if call["method"] == "graphql"]
    assert len(transitions) == (1 if mutation else 0)
    if mutation:
        assert mutation in transitions[0]["query"]
        assert transitions[0]["args"]["pullRequestId"] == "PR_node"
