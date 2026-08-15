from typing import List, Optional
from pydantic import BaseModel, Field


class EntityIn(BaseModel):
    id: Optional[str] = None
    name: str
    category: str
    layer: str
    description: Optional[str] = ""
    website: Optional[str] = ""
    payment_type: Optional[str] = ""
    role: Optional[str] = ""
    technologies: List[str] = []
    apis: List[str] = []
    auth_mechanisms: List[str] = []
    regulations: List[str] = []
    security_considerations: Optional[str] = ""
    sources: List[str] = []


class EntityOut(EntityIn):
    id: str


class RiskIn(BaseModel):
    entity_id: str
    layer: str
    component: Optional[str] = ""
    stride_category: str
    threat: str
    asset: Optional[str] = ""
    description: Optional[str] = ""
    damage: int = Field(ge=1, le=10)
    reproducibility: int = Field(ge=1, le=10)
    exploitability: int = Field(ge=1, le=10)
    affected_users: int = Field(ge=1, le=10)
    discoverability: int = Field(ge=1, le=10)
    impact: Optional[str] = ""
    existing_controls: Optional[str] = ""
    recommended_controls: Optional[str] = ""
    framework_mapping: List[str] = []
    source: Optional[str] = ""
    confidence: str = "Medium"


class RiskOut(RiskIn):
    id: int
    entity_type: Optional[str] = ""
    dread_score: float
    risk_level: str


class SourceOut(BaseModel):
    id: str
    title: str
    organization: Optional[str] = ""
    url: Optional[str] = ""
    date: Optional[str] = ""
    entity: Optional[str] = ""
    relevant_finding: Optional[str] = ""
    source_type: Optional[str] = ""
