"""
Simple configuration for the claims triage agent.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
import os


class ClaimsAgentConfig(BaseModel):
    """Configuration for the claims triage agent"""
    
    # Validation model (cheaper/faster)
    validation_model: str = Field("anthropic/claude-3-5-haiku-20241022", description="Model for validation node")
    
    # Analysis model (more powerful)
    main_model: str = Field("anthropic/claude-sonnet-4-20250514", description="Model for main processes")
    
    # Thresholds for risk analysis and human review
    high_risk_threshold: float = Field(0.7, description="High risk threshold")