"""Core schema definitions for SystemBlueprint output."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class SystemType(str, Enum):
    WEB_APP = "web_app"
    API_SERVICE = "api_service"
    DATA_PIPELINE = "data_pipeline"
    DEFI_PROTOCOL = "defi_protocol"
    AUTOMATION_WORKFLOW = "automation_workflow"
    ML_SYSTEM = "ml_system"
    BOT_SERVICE = "bot_service"
    MARKETPLACE = "marketplace"
    INTEGRATION_HUB = "integration_hub"


class ActorType(str, Enum):
    USER = "user"
    SYSTEM = "system"
    EXTERNAL_SERVICE = "external_service"


class ConstraintCategory(str, Enum):
    TECHNICAL = "technical"
    BUSINESS = "business"
    REGULATORY = "regulatory"
    PERFORMANCE = "performance"
    SECURITY = "security"


class Priority(str, Enum):
    MUST = "must"
    SHOULD = "should"
    NICE_TO_HAVE = "nice_to_have"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"


class TaskPriority(str, Enum):
    P0 = "p0"
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"


class Complexity(str, Enum):
    TRIVIAL = "trivial"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    EPIC = "epic"


# --- Sub-models ---


class Actor(BaseModel):
    name: str
    type: ActorType
    description: str
    interactions: list[str] = Field(default_factory=list)


class Constraint(BaseModel):
    category: ConstraintCategory
    description: str
    priority: Priority


class EntityRelation(BaseModel):
    target: str
    relation_type: str  # e.g., "has_many", "belongs_to", "references"
    description: str = ""


class Entity(BaseModel):
    name: str
    description: str
    attributes: list[str] = Field(default_factory=list)
    relationships: list[EntityRelation] = Field(default_factory=list)


class Module(BaseModel):
    name: str
    responsibility: str
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)


class DataFlowEdge(BaseModel):
    source: str
    target: str
    data_type: str
    description: str = ""


class StateTransition(BaseModel):
    entity: str
    from_state: str
    to_state: str
    trigger: str
    description: str = ""


class RiskPoint(BaseModel):
    area: str
    description: str
    severity: Severity
    mitigation: str = ""


class ApiEndpoint(BaseModel):
    method: HttpMethod
    path: str
    summary: str
    request_body: Optional[str] = None
    response: str = ""


class DevTask(BaseModel):
    title: str
    module: str
    priority: TaskPriority
    estimated_complexity: Complexity
    description: str = ""
    dependencies: list[str] = Field(default_factory=list)


class OpenQuestion(BaseModel):
    question: str
    context: str = ""
    impact: str = ""
    suggested_default: Optional[str] = None


# --- Top-level Blueprint ---


class SystemBlueprint(BaseModel):
    """The core output schema of the Requirement Architect engine."""

    system_type: SystemType
    business_goal: str = Field(..., max_length=500)
    actors: list[Actor] = Field(..., min_length=1)
    constraints: list[Constraint] = Field(..., min_length=1)
    core_entities: list[Entity] = Field(..., min_length=1)
    core_modules: list[Module] = Field(..., min_length=1)
    data_flow: list[DataFlowEdge] = Field(..., min_length=1)
    state_flow: list[StateTransition] = Field(..., min_length=1)
    risk_points: list[RiskPoint] = Field(..., min_length=1)
    api_drafts: list[ApiEndpoint] = Field(..., min_length=1)
    dev_tasks: list[DevTask] = Field(..., min_length=1)
    open_questions: list[OpenQuestion] = Field(..., min_length=1)

    @field_validator("business_goal")
    @classmethod
    def business_goal_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("business_goal must not be empty")
        return v
