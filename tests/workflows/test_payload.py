"""Dispatch validation accepts valid refs and rejects malformed identifiers."""

import json

import pytest


@pytest.fixture
def payload():
    return {
        "repo": "gardenlinux",
        "pr_number": "123",
        "commit_sha": "a" * 40,
        "ref": "feature/o'connor",
        "event": "pr_success",
    }


@pytest.mark.parametrize(
    "event,key",
    [("workflow_dispatch", "inputs"), ("repository_dispatch", "client_payload")],
)
def test_valid_payload(workflow_step, run_javascript, payload, event, key):
    step = workflow_step("docs-pr.yml", "create-pr", step_id="payload")
    script = step["with"]["script"]
    result = run_javascript(
        script, context={"eventName": event, "payload": {key: payload}}
    )
    assert result.returncode == 0, result.stderr
    outputs = json.loads(result.stdout)["outputs"]
    assert outputs["ref"] == payload["ref"]
    assert json.loads(outputs["payload"]) == payload


@pytest.mark.parametrize(
    "key,value",
    [
        ("repo", "x,$(evil)"),
        ("pr_number", "1;evil"),
        ("commit_sha", "short"),
        ("event", "unknown"),
        ("ref", "bad\nref"),
        ("ref", "-main"),
    ],
)
def test_invalid_payload(workflow_step, run_javascript, payload, key, value):
    step = workflow_step("docs-pr.yml", "create-pr", step_id="payload")
    script = step["with"]["script"]
    result = run_javascript(
        script,
        context={
            "eventName": "repository_dispatch",
            "payload": {"client_payload": {**payload, key: value}},
        },
    )
    assert result.returncode != 0
