"""Check pinning policy without freezing a particular supported release."""

import re


def test_tool_pins(workflow):
    for name in ["aggregated-repo-docs.yml", "docs-checks.yml"]:
        for job in workflow(name)["jobs"].values():
            for step in job.get("steps", []):
                action = step.get("uses", "")
                if action and not action.startswith("./"):
                    assert re.search(r"@[a-f0-9]{40}$", action), action
    installs = "\n".join(
        step.get("run", "")
        for step in workflow("docs-checks.yml")["jobs"]["woke"]["steps"]
    )
    version = re.search(r"github\.com/get-woke/woke@([^\s]+)", installs)
    assert version is not None
    assert re.fullmatch(r"v\d+\.\d+\.\d+(?:[-+][\w.-]+)?|[a-f0-9]{40}", version[1])
