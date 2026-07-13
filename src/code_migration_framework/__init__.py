"""Angular to React migration framework."""

from .models import MigrationConfig, MigrationState

__all__ = ["MigrationConfig", "MigrationState", "build_migration_graph", "run_migration"]


def build_migration_graph():
    from .graph import build_migration_graph as _build_migration_graph

    return _build_migration_graph()


def run_migration(*args, **kwargs):
    from .graph import run_migration as _run_migration

    return _run_migration(*args, **kwargs)
