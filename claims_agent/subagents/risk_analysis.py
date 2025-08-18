"""
Elite Risk Analysis ReAct Agent for Fraud Detection and Suspicious Pattern Recognition.
"""
from typing import Dict, Any, List
from datetime import datetime
from langgraph.prebuilt import create_react_agent
from langchain.tools import tool
from ..utils import load_chat_model
from pydantic import BaseModel
from ..state import ClaimsState
from langchain_core.runnables import RunnableConfig
from ..configuration import ClaimsAgentConfig


class RiskAssessment(BaseModel):
    """Structured output for comprehensive risk analysis"""
    is_suspicious: bool
    risk_score: float  # 0.0 to 1.0
    risk_reasons: List[str] = []
    fraud_indicators: List[str] = []
    confidence_level: float  # 0.0 to 1.0
    investigative_summary: str


@tool
def query_claimant_history(claimant_id: str) -> str:
    """
    Query historical claims data for fraud pattern analysis.
    
    Args:
        claimant_id: The claimant identifier to investigate
        
    Returns:
        JSON string with claimant's claims history and patterns
    """
    # Mock claims history database - in production this would query actual fraud database
    mock_history = {
        "CLM-001": {
            "total_claims": 1,
            "last_claim_days_ago": 365,
            "total_claimed": 15000,
            "claim_types": ["auto"],
            "fraud_flags": []
        },
        "CLM-002": {
            "total_claims": 7,
            "last_claim_days_ago": 45,
            "total_claimed": 85000,
            "claim_types": ["auto", "property", "medical"],
            "fraud_flags": ["frequent_claimant", "amount_escalation"]
        },
        "CLM-FRAUD": {
            "total_claims": 12,
            "last_claim_days_ago": 15,
            "total_claimed": 150000,
            "claim_types": ["property", "theft"],
            "fraud_flags": ["serial_claimant", "suspicious_timing", "inflated_amounts"]
        }
    }
    
    history = mock_history.get(claimant_id, {
        "total_claims": 0,
        "last_claim_days_ago": None,
        "total_claimed": 0,
        "claim_types": [],
        "fraud_flags": []
    })
    
    return f"Claimant {claimant_id} history: {history}"


@tool
def analyze_claim_patterns(claim_type: str, amount: float, description: str) -> str:
    """
    Analyze claim against known fraud patterns and statistical benchmarks.
    
    Args:
        claim_type: Type of claim being analyzed
        amount: Claim amount for statistical comparison  
        description: Claim description for linguistic analysis
        
    Returns:
        Pattern analysis results with fraud risk indicators
    """
    # Mock fraud patterns database
    fraud_patterns = {
        "auto": {
            "avg_amount": 8500,
            "suspicious_keywords": ["totaled", "stolen", "vandalized"],
            "high_risk_amounts": [">50000", "round_numbers"],
            "common_fraud_scenarios": ["staged_accidents", "phantom_repairs"]
        },
        "property": {
            "avg_amount": 12000,
            "suspicious_keywords": ["fire", "flood", "theft", "vandalism"],
            "high_risk_amounts": [">75000", "just_under_limits"],
            "common_fraud_scenarios": ["arson_for_profit", "staged_burglaries"]
        },
        "medical": {
            "avg_amount": 5500,
            "suspicious_keywords": ["chronic", "ongoing", "permanent"],
            "high_risk_amounts": [">25000", "increasing_treatments"],
            "common_fraud_scenarios": ["billing_fraud", "phantom_treatments"]
        }
    }
    
    patterns = fraud_patterns.get(claim_type, {})
    findings = []
    
    # Amount analysis
    avg_amount = patterns.get("avg_amount", 10000)
    if amount > avg_amount * 3:
        findings.append(f"ALERT: Amount ${amount:,.2f} is {amount/avg_amount:.1f}x higher than average")
    
    if amount % 1000 == 0 and amount > 10000:
        findings.append(f"PATTERN: Round number amount ${amount:,.2f} - common in fraud")
    
    # Description analysis  
    suspicious_keywords = patterns.get("suspicious_keywords", [])
    desc_lower = description.lower()
    matches = [kw for kw in suspicious_keywords if kw in desc_lower]
    if matches:
        findings.append(f"KEYWORDS: Suspicious terms found: {matches}")
    
    if len(description.strip()) < 25:
        findings.append("PATTERN: Unusually brief description - potential red flag")
    
    return " | ".join(findings) if findings else "No significant fraud patterns detected"


@tool
def check_timing_anomalies(submitted_date: str, incident_date: str) -> str:
    """
    Analyze timing patterns for fraud indicators.
    
    Args:
        submitted_date: When claim was submitted
        incident_date: When incident allegedly occurred
        
    Returns:
        Timing analysis with fraud risk factors
    """
    try:
        submitted = datetime.fromisoformat(submitted_date)
        incident = datetime.fromisoformat(incident_date)
        
        time_diff = submitted - incident
        days_diff = time_diff.days
        
        anomalies = []
        
        # Immediate submission (same day) - could indicate pre-planning
        if days_diff == 0:
            anomalies.append("IMMEDIATE: Claim submitted same day as incident - investigate pre-planning")
        
        # Very quick submission (1-2 days) - suspicious for complex claims
        elif days_diff <= 2:
            anomalies.append(f"RAPID: {days_diff} day submission - unusually fast for complex incidents")
        
        # Delayed submission near policy deadlines
        elif days_diff > 300:
            anomalies.append(f"DELAYED: {days_diff} days delay - possible deadline manipulation")
        
        # Weekend incidents (statistically higher fraud rates)
        if incident.weekday() >= 5:
            anomalies.append("WEEKEND: Incident on weekend - higher statistical fraud correlation")
        
        # Holiday incidents
        if incident.month == 12 and incident.day >= 20:
            anomalies.append("HOLIDAY: Holiday season incident - elevated fraud risk period")
            
        return " | ".join(anomalies) if anomalies else "No significant timing anomalies detected"
        
    except Exception as e:
        return f"TIMING_ERROR: Could not parse dates - {str(e)}"


async def analyze_fraud_risk(state: ClaimsState, config: RunnableConfig) -> Dict[str, Any]:
    """
    Elite ReAct Agent for comprehensive fraud detection and risk assessment.
    """
    
    if not state.get("is_valid", False):
        return {"is_suspicious": False, "risk_score": 0.0, "risk_reasons": []}
    
    
    configurable = config.get("configurable", {})
    
    # Initialize the powerful analysis model
    llm = load_chat_model(configurable.get("main_model"))
    
    # Create forensic investigation tools
    tools = [query_claimant_history, analyze_claim_patterns, check_timing_anomalies]
    
    # Elite Fraud Detection Prompt Architecture
    prompt_template = f"""
You are an elite Fraud Detection Specialist with 20+ years of forensic insurance investigation experience. Your mission is to conduct a comprehensive fraud risk assessment using advanced analytical methodologies and statistical pattern recognition.

## OBJECTIVE
Execute a systematic fraud investigation to determine suspicious activity probability, quantify risk exposure, and provide actionable intelligence for claim disposition. Deliver forensic-quality analysis with statistical confidence metrics.

## DOMAIN EXPERTISE
- Insurance fraud investigation and pattern recognition
- Statistical anomaly detection and behavioral analysis  
- Forensic claims analysis and evidence correlation
- Risk scoring methodologies and actuarial assessments
- Financial crime detection and investigation protocols

## INVESTIGATIVE FRAMEWORK

### CLAIM UNDER INVESTIGATION
```
Claim ID: {state.get("claim_id")}
Claimant: {state.get("claimant_id")}
Policy: {state.get("policy_id")}
Type: {state.get("claim_type")}
Amount: ${state.get("amount"):,.2f}
Description: {state.get("description")}
Submitted: [Investigation Required]
Incident: [Investigation Required]
```

### FORENSIC INVESTIGATION PROTOCOL

**Phase 1: Historical Intelligence Gathering**
- Query claimant history for pattern analysis
- Investigate prior claim frequency and amounts
- Identify behavioral anomalies and escalation patterns
- Cross-reference against fraud databases

**Phase 2: Statistical Pattern Analysis** 
- Benchmark claim against actuarial norms
- Analyze amount patterns and statistical outliers
- Examine description for linguistic fraud indicators
- Compare against known fraud scenario templates

**Phase 3: Temporal Forensics**
- Investigate submission timing anomalies
- Analyze incident-to-claim temporal patterns
- Identify strategic timing manipulations
- Correlate with high-fraud periods

**Phase 4: Risk Quantification**
- Synthesize evidence into probability assessment
- Calculate composite risk score (0.0-1.0)
- Assign confidence interval to findings
- Provide investigative recommendations

## TOOLS FOR FORENSIC INVESTIGATION
You have access to query_claimant_history, analyze_claim_patterns, and check_timing_anomalies. Use systematically to build evidence base.

## ANALYTICAL OUTPUT FORMAT

**FRAUD RISK ASSESSMENT**: [SUSPICIOUS/NOT SUSPICIOUS]

**RISK SCORE**: [0.0-1.0] - Quantified probability of fraudulent activity

**EVIDENCE SUMMARY**:
- [Key finding 1 with statistical basis]
- [Key finding 2 with behavioral analysis] 
- [Key finding 3 with pattern correlation]

**FRAUD INDICATORS**:
- [Specific red flags identified]
- [Anomalous patterns detected]
- [Statistical deviations noted]

**CONFIDENCE LEVEL**: [0.0-1.0] - Certainty in assessment

**INVESTIGATIVE RECOMMENDATION**: 
[Specific action: APPROVE/DENY/INVESTIGATE/SURVEIL/AUDIT]

## INVESTIGATIVE CONSTRAINTS
- Use statistical evidence and documented patterns only
- Maintain objectivity - focus on data, not assumptions
- Flag cases requiring specialized fraud unit escalation
- Provide clear rationale for all risk determinations
- Consider both false positive and false negative implications

**CRITICAL**: This claim involves significant financial exposure. Apply forensic-level rigor to your investigation.

Execute comprehensive fraud risk assessment now.
"""
    
    # Create elite ReAct fraud detection agent
    agent = create_react_agent(model=llm, tools=tools, prompt=prompt_template, config_schema=ClaimsAgentConfig, state_schema=ClaimsState)
    
    return agent