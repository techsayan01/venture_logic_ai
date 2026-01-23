from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime

# --- Atomic Decomposition Schemas ---

class ExtractedVariables(BaseModel):
    target_audience: Optional[str] = None
    problem_statement: Optional[str] = None
    solution_description: Optional[str] = None
    revenue_model: Optional[str] = None
    pricing_strategy: Optional[str] = None
    tech_stack: List[str] = []
    competitors_mentioned: List[str] = []
    
    # Economic assumptions
    cac_assumption: Optional[float] = None
    ltv_assumption: Optional[float] = None
    cost_per_user: Optional[float] = None
    
    # Strategic claims
    moats: List[str] = []

# --- API Request/Response Schemas ---

class VentureCreate(BaseModel):
    name: Optional[str] = "Untitled Venture"

class ValidationResponse(BaseModel):
    report_id: UUID
    status: str
    message: str

class ReportOutput(BaseModel):
    id: UUID
    status: str
    vcs_score: Optional[float]
    market_validity_score: Optional[float]
    economic_viability_score: Optional[float]
    defensibility_score: Optional[float]
    
    skeptic_findings: Optional[Dict[str, Any]]
    quant_findings: Optional[Dict[str, Any]]
    strategist_findings: Optional[Dict[str, Any]]
    
    created_at: datetime
    completed_at: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
