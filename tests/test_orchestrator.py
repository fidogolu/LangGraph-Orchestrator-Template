"""Basic tests for the orchestrator graph structure."""

import pytest  # noqa: F401 — used by test runners

from orchestrator import OrchestratorState, RouteDecision, build_graph


def test_graph_builds():
    """Verify that the graph can be constructed without errors."""
    graph = build_graph()
    assert graph is not None


def test_route_decision_schema():
    """Verify that RouteDecision schema works as expected."""
    decision = RouteDecision(
        destination="default",
        confidence=0.85,
        reason="test reason",
        reformulated_query="test query",
    )
    assert decision.destination == "default"
    assert 0.0 <= decision.confidence <= 1.0


def test_orchestrator_state_types():
    """Verify that OrchestratorState TypedDict accepts valid data."""
    state: OrchestratorState = {
        "user_query": "test query",
        "route": None,
        "response": None,
        "error": None,
        "retry_count": 0,
    }
    assert state["user_query"] == "test query"
