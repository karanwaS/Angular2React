from __future__ import annotations

from pathlib import Path
from typing import TypedDict

try:
    from langgraph.graph import END, StateGraph
except ImportError:  # pragma: no cover - exercised only when LangGraph is unavailable.
    END = "__end__"

    class StateGraph:  # type: ignore[override]
        def __init__(self, _state_type):
            self._nodes = {}
            self._edges = {}
            self._conditional = {}
            self._entry_point = None

        def add_node(self, name, fn):
            self._nodes[name] = fn

        def add_edge(self, source, target):
            self._edges[source] = target

        def add_conditional_edges(self, source, predicate, mapping):
            self._conditional[source] = (predicate, mapping)

        def set_entry_point(self, name):
            self._entry_point = name

        def compile(self):
            return _FallbackCompiledGraph(self)


    class _FallbackCompiledGraph:
        def __init__(self, graph):
            self.graph = graph

        def invoke(self, payload):
            state = payload["state"]
            current = self.graph._entry_point
            while current and current != END:
                state = self.graph._nodes[current]({"state": state})["state"]
                if current in self.graph._conditional:
                    predicate, mapping = self.graph._conditional[current]
                    branch = predicate({"state": state})
                    if branch == "end":
                        current = END
                    else:
                        current = mapping[branch]
                    continue
                current = self.graph._edges.get(current, END)
            return {"state": state}

from .analyzers import analyze_project
from .generators import build_migration_map, generate_react_artifacts, materialize_artifacts
from .models import MigrationConfig, MigrationState
from .refiner import refine_based_on_validation
from .validators import static_analysis_checks, validate_artifacts


class GraphState(TypedDict, total=False):
    state: MigrationState


def discover_project(payload: GraphState) -> GraphState:
    state = payload["state"]
    state.logs.append(f"Discovering Angular project at {state.config.source_dir}")
    return {"state": state}


def analyze_node(payload: GraphState) -> GraphState:
    state = payload["state"]
    state.inventory = analyze_project(state.config.source_dir, state.config.allowed_extensions)
    state.logs.append(
        f"Analyzed project: {len(state.inventory.components)} components, {len(state.inventory.services)} services."
    )
    return {"state": state}


def map_node(payload: GraphState) -> GraphState:
    state = payload["state"]
    state.migration_map = build_migration_map(state)
    state.logs.append(f"Built migration map for {len(state.migration_map)} categories.")
    return {"state": state}


def generate_node(payload: GraphState) -> GraphState:
    state = payload["state"]
    state.artifacts = generate_react_artifacts(state)
    materialize_artifacts(state.artifacts, state.config.target_dir)
    state.logs.append(f"Generated {len(state.artifacts)} React artifact(s).")
    return {"state": state}


def validate_node(payload: GraphState) -> GraphState:
    state = payload["state"]
    target_dir = state.config.target_dir
    state.validation_issues = validate_artifacts(state.artifacts, target_dir)
    state.validation_issues.extend(static_analysis_checks(target_dir))
    state.logs.append(f"Validation produced {len(state.validation_issues)} issue(s).")
    if not state.validation_issues:
        state.done = True
    return {"state": state}


def refine_node(payload: GraphState) -> GraphState:
    state = payload["state"]
    state = refine_based_on_validation(state)
    return {"state": state}


def should_continue(payload: GraphState) -> str:
    state = payload["state"]
    if state.done:
        return "end"
    if state.validation_issues and state.iteration < state.config.max_iterations:
        return "refine"
    return "end"


def build_migration_graph() -> StateGraph:
    graph = StateGraph(GraphState)
    graph.add_node("discover_project", discover_project)
    graph.add_node("analyze_project", analyze_node)
    graph.add_node("map_to_react", map_node)
    graph.add_node("generate_react_artifacts", generate_node)
    graph.add_node("validate_output", validate_node)
    graph.add_node("refine_output", refine_node)

    graph.set_entry_point("discover_project")
    graph.add_edge("discover_project", "analyze_project")
    graph.add_edge("analyze_project", "map_to_react")
    graph.add_edge("map_to_react", "generate_react_artifacts")
    graph.add_edge("generate_react_artifacts", "validate_output")
    graph.add_conditional_edges("validate_output", should_continue, {"refine": "refine_output", "end": END})
    graph.add_edge("refine_output", "generate_react_artifacts")
    return graph


def run_migration(config: MigrationConfig) -> MigrationState:
    state = MigrationState(config=config)
    app = build_migration_graph().compile()
    result = app.invoke({"state": state})
    return result["state"]
