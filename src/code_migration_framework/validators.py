from __future__ import annotations

import subprocess
from pathlib import Path

from .models import ReactArtifact, ValidationIssue


def validate_artifacts(artifacts: list[ReactArtifact], target_dir: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if not artifacts:
        issues.append(ValidationIssue(severity="high", message="No React artifacts were generated."))
        return issues

    seen_paths: set[str] = set()
    for artifact in artifacts:
        if artifact.path in seen_paths:
            issues.append(ValidationIssue(severity="medium", message=f"Duplicate artifact path: {artifact.path}", file=artifact.path))
        seen_paths.add(artifact.path)
        if not artifact.content.strip():
            issues.append(ValidationIssue(severity="high", message="Empty artifact content.", file=artifact.path))

    if not target_dir.exists():
        issues.append(ValidationIssue(severity="medium", message="Target directory does not exist yet; files have not been materialized."))
    return issues


def run_command(command: list[str], cwd: Path) -> tuple[int, str]:
    try:
        completed = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
        output = "\n".join(filter(None, [completed.stdout, completed.stderr]))
        return completed.returncode, output
    except FileNotFoundError as exc:
        return 127, str(exc)


def static_analysis_checks(target_dir: Path) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if (target_dir / "package.json").exists():
        code, output = run_command(["npm", "run", "lint"], target_dir)
        if code != 0:
            issues.append(ValidationIssue(severity="medium", message=f"Lint failed: {output[:500]}"))
        code, output = run_command(["npm", "test", "--", "--runInBand"], target_dir)
        if code != 0:
            issues.append(ValidationIssue(severity="medium", message=f"Test suite failed: {output[:500]}"))
    return issues

