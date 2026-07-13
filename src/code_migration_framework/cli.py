from __future__ import annotations

import argparse
from pathlib import Path

from .llm import build_azure_openai_client, load_azure_openai_settings
from .graph import run_migration
from .models import MigrationConfig


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Migrate Angular apps to React using a LangGraph workflow.")
    parser.add_argument("--source", required=True, help="Path to the Angular project.")
    parser.add_argument("--target", required=True, help="Path where React artifacts should be generated.")
    parser.add_argument("--iterations", type=int, default=3, help="Maximum refinement passes.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = load_azure_openai_settings(Path(".env"))
    llm_client = build_azure_openai_client(settings)
    config = MigrationConfig(
        source_dir=Path(args.source).resolve(),
        target_dir=Path(args.target).resolve(),
        max_iterations=args.iterations,
        llm_client=llm_client,
    )
    state = run_migration(config)
    print("Migration complete:", state.done)
    print("Artifacts generated:", len(state.artifacts))
    print("Validation issues:", len(state.validation_issues))
    for log in state.logs:
        print("-", log)


if __name__ == "__main__":
    main()
