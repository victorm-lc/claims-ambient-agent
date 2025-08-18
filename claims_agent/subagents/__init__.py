"""
Subagents package for specialized AI analysis tasks.
"""

from .risk_analysis import analyze_fraud_risk
from .contract_compliance import analyze_contract_compliance

__all__ = [
    "analyze_fraud_risk",
    "analyze_contract_compliance",
]