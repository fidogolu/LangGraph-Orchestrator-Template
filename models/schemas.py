# models/schemas.py
"""
Pydantic and TypedDict schemas for the orchestrator graph.

This module defines the data contracts used across the application.
Extend or modify these schemas to fit your specific use case.
"""

from typing import TypedDict, List, Optional, Any
from pydantic import BaseModel, Field


class BaseSchema(BaseModel):
    """Base model with common configuration for all schemas."""

    class Config:
        extra = "forbid"
        validate_assignment = True


# ─────────────────────────────────────────────
#  Example generic schemas — extend as needed
# ─────────────────────────────────────────────


class EntityA(BaseModel):
    """Example schema for Entity A — replace with your domain model."""

    id: Optional[int] = None
    name: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class EntityB(BaseModel):
    """Example schema for Entity B — replace with your domain model."""

    id: Optional[int] = None
    description: str
    tags: List[str] = Field(default_factory=list)


class ProcessingResult(BaseModel):
    """Generic result schema for pipeline outputs."""

    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


# ─────────────────────────────────────────────
#  Graph State TypedDicts — extend as needed
# ─────────────────────────────────────────────


class BaseGraphState(TypedDict, total=False):
    """Base state structure for graph pipelines."""

    # Input
    input_data: Any
    # Processing
    intermediate_results: List[Any]
    # Output
    output: Optional[Any]
    # Control
    error: Optional[str]
    metadata: dict[str, Any]
