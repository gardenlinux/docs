"""An unchanged lock succeeds without publishing a commit or branch."""


def test_unchanged_lock(workflow_step, run_bash, git_repo):
    directory, git = git_repo
    (directory / "repos-config.json").write_text('{"repos": []}\n', encoding="utf-8")
    git("add", "repos-config.json")
    git("commit", "-m", "initial")
    output = directory / "outputs"
    step = workflow_step("docs-pr.yml", "create-pr", step_id="commit")
    result = run_bash(
        step["run"],
        cwd=directory,
        env={
            "GITHUB_OUTPUT": str(output),
            "DOCS_REPO": "gardenlinux",
            "SOURCE_PR": "1",
            "COMMIT_SHA": "a" * 40,
        },
    )
    assert result.returncode == 0, result.stderr
    assert output.read_text(encoding="utf-8").strip() == "changed=false"
    assert git("rev-list", "--count", "HEAD") == "1"
