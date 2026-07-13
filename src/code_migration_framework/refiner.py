from __future__ import annotations

from .models import MigrationState


def refine_based_on_validation(state: MigrationState) -> MigrationState:
    if not state.validation_issues:
        state.done = True
        state.logs.append("Validation passed; migration is complete.")
        return state

    state.iteration += 1
    state.logs.append(f"Refinement pass {state.iteration}: {len(state.validation_issues)} issue(s) detected.")

    if state.iteration >= state.config.max_iterations:
        state.done = True
        state.logs.append("Maximum iterations reached; stopping refinement loop.")
    return state

