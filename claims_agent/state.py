"""
Simple state management for claims triage workflow.
"""
from typing import TypedDict, Optional, List, Dict, Any, Annotated
import operator
from pydantic import BaseModel


class InputState(BaseModel):
    """Raw input claim data that needs validation and cleaning"""
    input: str


class ClaimsState(TypedDict):
    """Simple state for claims triage workflow"""
    input: str

    # Core claim data
    claim_id: str
    claimant_id: str
    policy_id: str 
    claim_type: str
    amount: float
    description: str
    supporting_documents: List[Dict[str, Any]]
    
    # Processing flags
    is_valid: bool
    is_suspicious: bool
    has_contract_violations: bool
    needs_human_review: bool
    
    # Simple risk scoring
    risk_score: float  # 0.0 to 1.0
    risk_reasons: Annotated[List[str], operator.add]
    
    # Contract violations
    violations: Annotated[List[str], operator.add]
    
    # Final decision
    final_decision: Optional[str]  # "approved", "denied", "needs_review"
    
    # Tracking
    current_step: str
    errors: Annotated[List[str], operator.add]
    claimant_id: str
    policy_id: str 
    claim_type: str
    amount: float
    description: str
    supporting_documents: List[Dict[str, Any]]
    
    # Processing flags
    is_valid: bool
    is_suspicious: bool
    has_contract_violations: bool
    needs_human_review: bool
    
    # Simple risk scoring
    risk_score: float  # 0.0 to 1.0
    risk_reasons: Annotated[List[str], operator.add]
    
    # Contract violations
    violations: Annotated[List[str], operator.add]
    
    # Final decision
    final_decision: Optional[str]  # "approved", "denied", "needs_review"
    
    # Tracking
    current_step: str
    errors: Annotated[List[str], operator.add]

class OutputState(BaseModel):
    """Output state for claims triage workflow"""
    final_decision: Optional[str]  # "approved", "denied", "needs_review"
    risk_score: float  # 0.0 to 1.0
    risk_reasons: Annotated[List[str], operator.add]
    violations: Annotated[List[str], operator.add]
    supporting_documents: List[Dict[str, Any]]
