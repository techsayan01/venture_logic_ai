from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.sql import func
import uuid
from database import Base

class Venture(Base):
    __tablename__ = "ventures"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Founder's Claims (extracted)
    claims_snapshot = Column(JSONB, nullable=True) 

class ValidationReport(Base):
    __tablename__ = "validation_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venture_id = Column(UUID(as_uuid=True), ForeignKey("ventures.id"))
    status = Column(String, default="PENDING") # PENDING, COMPLETED, FAILED
    
    # Venture Confidence Score
    vcs_score = Column(Float, nullable=True)
    market_validity_score = Column(Float, nullable=True)
    economic_viability_score = Column(Float, nullable=True)
    defensibility_score = Column(Float, nullable=True)
    
    # Agent Outputs (stored as JSON)
    skeptic_findings = Column(JSONB, nullable=True)
    quant_findings = Column(JSONB, nullable=True)
    strategist_findings = Column(JSONB, nullable=True)
    
    # Critical Logic Failures
    logic_failures = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

class AgentLog(Base):
    __tablename__ = "agent_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    report_id = Column(UUID(as_uuid=True), ForeignKey("validation_reports.id"))
    agent_name = Column(String, nullable=False)
    step = Column(String, nullable=True)
    message = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
