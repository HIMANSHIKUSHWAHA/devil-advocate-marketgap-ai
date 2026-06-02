from pydantic import BaseModel, Field
from typing import Optional, Literal
from enum import Enum


class IdeaCategory(str, Enum):
    CAFE_RESTAURANT = "cafe_restaurant"
    FITNESS_WELLNESS = "fitness_wellness"
    SAAS_STARTUP = "saas_startup"
    RETAIL = "retail"
    OTHER = "other"


class IdeaRequest(BaseModel):
    idea: str = Field(..., min_length=10, max_length=500, description="The business idea to analyze")
    location: Optional[str] = Field(None, description="City/region for local businesses")
    category: IdeaCategory = IdeaCategory.OTHER
    target_customer: Optional[str] = Field(None, description="Who is the target customer")
    budget: Optional[str] = Field(None, description="Rough budget range")


class AgentMessage(BaseModel):
    agent: Literal["scout", "skeptic", "rival", "voice_of_customer", "strategist"]
    content: str
    data: Optional[dict] = None


class KillCriterion(BaseModel):
    condition: str
    metric: str
    threshold: str
    monitoring_active: bool = False


class Verdict(str, Enum):
    GO = "GO"
    PIVOT = "PIVOT"
    KILL = "KILL"
    TEST_FIRST = "TEST_FIRST"


class AnalysisResult(BaseModel):
    idea: str
    verdict: Verdict
    confidence: int = Field(..., ge=0, le=100)
    summary: str
    agent_outputs: list[AgentMessage]
    kill_criteria: list[KillCriterion]
    opportunity_gaps: list[str]
    pivot_suggestions: list[str]
