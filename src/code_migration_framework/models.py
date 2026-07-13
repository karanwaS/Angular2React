from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class FileSummary:
    path: str
    kind: str
    purpose: str
    exports: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)


@dataclass
class ProjectInventory:
    root: str
    package_manager: str = "unknown"
    framework_version: str = "unknown"
    source_files: list[str] = field(default_factory=list)
    components: list[FileSummary] = field(default_factory=list)
    services: list[FileSummary] = field(default_factory=list)
    modules: list[FileSummary] = field(default_factory=list)
    routes: list[FileSummary] = field(default_factory=list)
    state_files: list[FileSummary] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


@dataclass
class ReactArtifact:
    path: str
    content: str
    reason: str


@dataclass
class ValidationIssue:
    severity: str
    message: str
    file: str | None = None


@dataclass
class MigrationConfig:
    source_dir: Path
    target_dir: Path
    max_iterations: int = 3
    allowed_extensions: tuple[str, ...] = (".ts", ".html", ".scss", ".css", ".json")
    use_llm: bool = True
    llm_client: Any | None = None


@dataclass
class MigrationState:
    config: MigrationConfig
    inventory: ProjectInventory | None = None
    migration_map: dict[str, Any] = field(default_factory=dict)
    artifacts: list[ReactArtifact] = field(default_factory=list)
    validation_issues: list[ValidationIssue] = field(default_factory=list)
    iteration: int = 0
    done: bool = False
    logs: list[str] = field(default_factory=list)
