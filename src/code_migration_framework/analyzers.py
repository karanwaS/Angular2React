from __future__ import annotations

import json
import re
from pathlib import Path

from .models import FileSummary, ProjectInventory

ANGULAR_COMPONENT_RE = re.compile(r"@Component\s*\(")
ANGULAR_SERVICE_RE = re.compile(r"@Injectable\s*\(")
ANGULAR_NG_MODULE_RE = re.compile(r"@NgModule\s*\(")


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def discover_source_files(root: Path, allowed_extensions: tuple[str, ...]) -> list[Path]:
    files: list[Path] = []
    for candidate in root.rglob("*"):
        if candidate.is_file() and candidate.suffix.lower() in allowed_extensions:
            files.append(candidate)
    return sorted(files)


def detect_package_manager(root: Path) -> str:
    if (root / "pnpm-lock.yaml").exists():
        return "pnpm"
    if (root / "yarn.lock").exists():
        return "yarn"
    if (root / "package-lock.json").exists():
        return "npm"
    return "unknown"


def detect_framework_version(root: Path) -> str:
    package_json = root / "package.json"
    if not package_json.exists():
        return "unknown"
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return "unknown"
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    return str(deps.get("@angular/core", "unknown"))


def summarize_file(path: Path, root: Path) -> FileSummary:
    content = _read_text(path)
    rel = path.relative_to(root).as_posix()
    kind = "unknown"
    purpose = "General source file"
    if path.name.endswith(".component.ts"):
        kind = "component"
        purpose = "Angular component"
    elif path.name.endswith(".service.ts"):
        kind = "service"
        purpose = "Angular service"
    elif path.name.endswith(".module.ts"):
        kind = "module"
        purpose = "Angular module"
    elif "routing" in path.name.lower() or "routes" in path.name.lower():
        kind = "route"
        purpose = "Routing configuration"
    elif "store" in path.name.lower() or "state" in path.name.lower():
        kind = "state"
        purpose = "Shared state logic"
    exports = re.findall(r"export\s+(?:class|function|const|interface|type)\s+([A-Za-z0-9_]+)", content)
    imports = re.findall(r"from\s+['\"]([^'\"]+)['\"]", content)
    return FileSummary(path=rel, kind=kind, purpose=purpose, exports=exports, imports=imports)


def analyze_project(root: Path, allowed_extensions: tuple[str, ...]) -> ProjectInventory:
    files = discover_source_files(root, allowed_extensions)
    inventory = ProjectInventory(
        root=str(root),
        package_manager=detect_package_manager(root),
        framework_version=detect_framework_version(root),
        source_files=[p.relative_to(root).as_posix() for p in files],
    )

    for path in files:
        summary = summarize_file(path, root)
        if summary.kind == "component" or ANGULAR_COMPONENT_RE.search(_read_text(path)):
            inventory.components.append(summary)
        if summary.kind == "service" or ANGULAR_SERVICE_RE.search(_read_text(path)):
            inventory.services.append(summary)
        if summary.kind == "module" or ANGULAR_NG_MODULE_RE.search(_read_text(path)):
            inventory.modules.append(summary)
        if summary.kind == "route":
            inventory.routes.append(summary)
        if summary.kind == "state":
            inventory.state_files.append(summary)

    if not inventory.components:
        inventory.notes.append("No Angular components detected; project may be library-only or misclassified.")
    if not inventory.routes:
        inventory.notes.append("No explicit route files detected; routing may be inline or implicit.")
    return inventory

