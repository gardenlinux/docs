"""Shell argument handling must include root and deeply nested Markdown files."""

import glob
import json
import shlex
from pathlib import Path


def test_link_arguments(workflow, run_bash, tmp_path):
    steps = workflow("docs-checks.yml")["jobs"]["linkcheck"]["steps"]
    arguments = None
    for step in steps:
        if step.get("uses", "").startswith("lycheeverse/lychee-action@"):
            arguments = step["with"]["args"]
        for line in step.get("run", "").splitlines():
            if "/lychee " in line:
                arguments = line.split(" ", 1)[1]
    assert arguments is not None, "No lychee invocation found"
    expected = {"docs/root.md", "docs/section/page.md", "docs/section/deep/page.md"}
    for name in expected:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    result = run_bash("printf '%s\\n' " + arguments, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    argv = result.stdout.splitlines()
    found = {
        Path(path).relative_to(tmp_path).as_posix()
        for argument in argv
        if argument.endswith(".md")
        for path in glob.glob(str(tmp_path / argument), recursive=True)
    }
    assert found == expected
    root = Path(__file__).resolve().parents[2]
    package = json.loads((root / "package.json").read_text(encoding="utf-8"))
    local = shlex.split(package["scripts"]["docs:linkcheck"])
    ci_indexes = argv[argv.index("--index-files") + 1]
    local_indexes = local[local.index("--index-files") + 1]
    assert ci_indexes == local_indexes
