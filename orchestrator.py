"""
=============================================================
 LangGraph Orchestrator Template — Multi-Agent Router
=============================================================

Stack : LangGraph + LangChain + OpenAI-compatible API
Prerequisites:
    pip install langgraph langchain-openai langchain-core pydantic
    Orchestrator LLM server on http://localhost:{ORCHESTRATOR_PORT}
    Agent LLM server on http://localhost:{AGENT_PORT}
=============================================================
"""

import asyncio
import os
from typing import Literal, Optional
from typing_extensions import TypedDict

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END


# ─────────────────────────────────────────────
#  LLM Clients (OpenAI-compatible endpoints)
#  Configurable via environment variables
# ─────────────────────────────────────────────

orchestrator_llm = ChatOpenAI(
    base_url=os.getenv("ORCHESTRATOR_BASE_URL", "http://localhost:10002/v1"),
    api_key=os.getenv("ORCHESTRATOR_API_KEY", "not-needed"),
    model=os.getenv("ORCHESTRATOR_MODEL", "orchestrator-model"),
    temperature=0.3,
)

agent_llm = ChatOpenAI(
    base_url=os.getenv("AGENT_BASE_URL", "http://localhost:10001/v1"),
    api_key=os.getenv("AGENT_API_KEY", "not-needed"),
    model=os.getenv("AGENT_MODEL", "agent-model"),
    temperature=0.6,
)


# ─────────────────────────────────────────────
#  State — Type definitions for the graph
# ─────────────────────────────────────────────


class RouteDecision(BaseModel):
    """Generic routing decision with confidence score."""

    destination: Literal["default", "custom_a", "custom_b", "custom_c", "unknown"]
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str
    reformulated_query: str


class OrchestratorState(TypedDict):
    """Main state for the orchestrator graph."""

    # Input
    user_query: str
    # Routing
    route: Optional[RouteDecision]
    # Output
    response: Optional[str]
    # Control
    error: Optional[str]
    retry_count: int


# ─────────────────────────────────────────────
#  Router Node — Generic routing system prompt
#  Override via environment variable for flexibility
# ─────────────────────────────────────────────

ROUTER_SYSTEM = os.getenv(
    "ROUTER_SYSTEM_PROMPT",
    """
You are a task routing orchestrator. Analyze the user query and route it to
the appropriate agent. Respond ONLY with valid JSON, no markdown.

Available agents:
- "default"    : General purpose handling
- "custom_a"   : Specialized domain A
- "custom_b"   : Specialized domain B
- "custom_c"   : Specialized domain C
- "unknown"    : Out of scope or ambiguous

Expected JSON format:
{
  "destination": "default|custom_a|custom_b|custom_c|unknown",
  "confidence": 0.0-1.0,
  "reason": "short explanation",
  "reformulated_query": "clarified query for the target agent"
}
""",
)

structured_router = orchestrator_llm.with_structured_output(RouteDecision)


async def router_node(state: OrchestratorState) -> dict:
    """Routing node — analyzes query and returns structured decision."""
    print(f"\n[ROUTER] Analyzing: {state['user_query']}")
    try:
        route = await structured_router.ainvoke(
            [
                SystemMessage(content=ROUTER_SYSTEM),
                HumanMessage(content=state["user_query"]),
            ]
        )
        print(f"  -> {route.destination.upper()} (confidence: {route.confidence:.0%})")
        print(f"  -> {route.reason}")
        return {"route": route, "retry_count": state.get("retry_count", 0)}
    except Exception as e:
        return {"error": str(e), "retry_count": state.get("retry_count", 0) + 1}


# ─────────────────────────────────────────────
#  Conditional Edge — routing decision logic
# ─────────────────────────────────────────────


def decide_route(state: OrchestratorState) -> str:
    """Returns the next node name based on routing decision."""
    if state.get("error"):
        if state["retry_count"] < 2:
            return "router"  # retry loop
        return "fallback"

    route = state["route"]
    if route is None or route.destination == "unknown" or route.confidence < 0.4:
        return "fallback"

    return route.destination


# ─────────────────────────────────────────────
#  Agent Nodes — Specialized handler factory
#  Configure prompts via AGENT_PROMPTS_CONFIG env var or extend dict
# ─────────────────────────────────────────────

AGENT_PROMPTS: dict[str, str] = {
    "default": (
        "You are a general-purpose assistant. " "Provide helpful, accurate responses."
    ),
    "custom_a": (
        "You are a specialized agent for domain A. " "Provide expert-level responses."
    ),
    "custom_b": (
        "You are a specialized agent for domain B. " "Provide expert-level responses."
    ),
    "custom_c": (
        "You are a specialized agent for domain C. " "Provide expert-level responses."
    ),
}


def make_agent_node(agent_name: str):
    """Factory — generates a node for each agent specialization."""
    system_prompt = AGENT_PROMPTS.get(agent_name, AGENT_PROMPTS["default"])

    async def agent_node(state: OrchestratorState) -> dict:
        query = state["route"].reformulated_query
        print(f"\n[AGENT:{agent_name.upper()}] Query: {query}")
        result = await agent_llm.ainvoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content=query),
            ]
        )
        return {"response": result.content}

    agent_node.__name__ = f"{agent_name}_node"
    return agent_node


# ─────────────────────────────────────────────
#  Fallback Node — Handles errors / unknown routes
# ─────────────────────────────────────────────


async def fallback_node(state: OrchestratorState) -> dict:
    """Handles errors or queries that don't match any agent."""
    if state.get("error"):
        msg = f"Technical error: {state['error']}"
    else:
        msg = (
            "I'm unable to process this request. "
            "It is out of scope or too ambiguous."
        )
    print(f"\n[FALLBACK] {msg}")
    return {"response": msg}


# ─────────────────────────────────────────────
#  Graph Construction
# ─────────────────────────────────────────────


def build_graph() -> StateGraph:
    """Builds and compiles the LangGraph state graph."""
    graph = StateGraph(OrchestratorState)

    # Nodes
    graph.add_node("router", router_node)
    graph.add_node("default", make_agent_node("default"))
    graph.add_node("custom_a", make_agent_node("custom_a"))
    graph.add_node("custom_b", make_agent_node("custom_b"))
    graph.add_node("custom_c", make_agent_node("custom_c"))
    graph.add_node("fallback", fallback_node)

    # Entry point
    graph.set_entry_point("router")

    # Conditional edges from router -> agents or fallback
    graph.add_conditional_edges(
        "router",
        decide_route,
        {
            "router": "router",  # retry loop
            "default": "default",
            "custom_a": "custom_a",
            "custom_b": "custom_b",
            "custom_c": "custom_c",
            "fallback": "fallback",
        },
    )

    # All agents and fallback terminate
    for node in ["default", "custom_a", "custom_b", "custom_c", "fallback"]:
        graph.add_edge(node, END)

    return graph.compile()


# ─────────────────────────────────────────────
#  Main Pipeline
# ─────────────────────────────────────────────

app = build_graph()


async def run(query: str) -> str:
    """Execute a single query through the orchestrator pipeline."""
    print("\n" + "=" * 60)
    print(f"  USER: {query}")
    print("=" * 60)

    initial_state: OrchestratorState = {
        "user_query": query,
        "route": None,
        "response": None,
        "error": None,
        "retry_count": 0,
    }

    final_state = await app.ainvoke(initial_state)

    print("\n-- RESPONSE --------------------------------------------")
    print(final_state["response"])
    print("-" * 44)
    return final_state["response"]


# ─────────────────────────────────────────────
#  Test Queries — Generic examples for validation
# ─────────────────────────────────────────────

TEST_QUERIES = [
    "How do I handle nested dictionary access in Python without KeyError?",
    "My VPN connects but I can't ping internal servers — what's wrong?",
    "My GPU is hitting 95°C under load — is this normal?",
    "I need to cancel my subscription and request a refund for the current month.",
    "What's the weather like in Paris tomorrow?",  # -> fallback
]


async def main():
    """Run all test queries sequentially."""
    for query in TEST_QUERIES:
        await run(query)
        await asyncio.sleep(0.5)


if __name__ == "__main__":
    asyncio.run(main())
