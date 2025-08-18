"""
Claims triage workflow graph with LLM-based validation and human interrupt.
"""
from typing import Dict, Any
from .utils import load_chat_model
from langgraph.types import interrupt
from langgraph.graph import StateGraph, END, START
from .state import ClaimsState, InputState
from .configuration import load_config
from .subagents.risk_analysis import analyze_fraud_risk
from .subagents.contract_compliance import analyze_contract_compliance
from pydantic import BaseModel


class CleanedClaimData(BaseModel):
    """Structured output for cleaned claim data"""
    claim_id: str
    claimant_id: str
    policy_id: str
    claim_type: str
    amount: float
    description: str
    supporting_documents: list[Dict[str, Any]] = []
    is_valid: bool
    validation_errors: list[str] = []


async def validate_claim_node(state: ClaimsState) -> Dict[str, Any]:
    """LLM-based validation with structured output"""
    config = load_config()
    
    # Initialize the validation model
    model = load_chat_model(config.validation_model)
    
    # Create structured LLM for validation
    structured_llm = model.with_structured_output(CleanedClaimData)
    
    # Create validation prompt
    validation_prompt = f"""
    You are a claims validation specialist. Clean and validate this claim data:
    
    Raw Input: 
    {state.get('raw_input', 'NOT_PROVIDED')}

    Raw Claim Data:


    Please:
    1. Clean and standardize all fields
    2. Validate required fields are present and reasonable
    3. Ensure amount is a positive number
    4. Normalize claim_type (e.g., "auto", "property", "medical", etc.)
    5. Set is_valid to true if all required fields are valid
    6. List any validation errors found
    
    Return the cleaned data with validation status.
    """
    
    # Get structured response from LLM
    cleaned_data = await structured_llm.ainvoke(validation_prompt)
    
    return {
        # Update all core fields from LLM response
        "claim_id": cleaned_data.claim_id,
        "claimant_id": cleaned_data.claimant_id,
        "policy_id": cleaned_data.policy_id,
        "claim_type": cleaned_data.claim_type,
        "amount": cleaned_data.amount,
        "description": cleaned_data.description,
        "supporting_documents": cleaned_data.supporting_documents,
        
        # Validation results
        "is_valid": cleaned_data.is_valid,
        "errors": cleaned_data.validation_errors,
        
        # Next step
        "current_step": "risk_analysis" if cleaned_data.is_valid else "rejected"
    }


def triage_and_interrupt_node(state: ClaimsState) -> Dict[str, Any]:
    """
    Consolidate AI analysis results and send ALL claims to Agent Inbox for human review.
    
    This node:
    1. Consolidates risk analysis and contract compliance results
    2. Formats comprehensive analysis for human reviewer
    3. Creates Agent Inbox interrupt with all AI context
    4. Returns human decision for workflow continuation
    """
    
    # Extract AI analysis results
    risk_score = state.get("risk_score", 0.0)
    risk_reasons = state.get("risk_reasons", [])
    is_suspicious = state.get("is_suspicious", False)
    has_violations = state.get("has_contract_violations", False)
    violations = state.get("violations", [])
    
    # Determine priority level for human reviewer
    if risk_score >= 0.8 or has_violations:
        priority = "🔴 URGENT"
        priority_reason = "High fraud risk or contract violations detected"
    elif risk_score >= 0.5 or is_suspicious:
        priority = "🟡 HIGH"
        priority_reason = "Moderate risk indicators present"
    else:
        priority = "🟢 NORMAL"
        priority_reason = "Standard processing recommended"
    
    # Generate comprehensive markdown description
    description = generate_claim_review_markdown(state, priority, priority_reason)
    
    # Create Agent Inbox interrupt
    interrupt_data = {
        "action_request": {
            "action": "Review Claim",
            "args": {
                "claim_id": state.get("claim_id"),
                "claimant_id": state.get("claimant_id"),
                "amount": state.get("amount", 0),
                "claim_type": state.get("claim_type"),
                "priority": priority,
                "ai_risk_score": risk_score,
                "ai_recommendation": get_ai_recommendation(state),
                "requires_attention": is_suspicious or has_violations
            }
        },
        "config": {
            "allow_ignore": False,  # All claims must be reviewed
            "allow_respond": True,
            "allow_edit": True,
            "allow_accept": True
        },
        "description": description
    }
    
    # Send interrupt and get human response
    human_responses = interrupt(interrupt_data)
    human_response = human_responses[0] if human_responses else {"type": "ignore"}
    
    # Process human decision
    final_decision = process_human_response(human_response)
    
    return {
        "needs_human_review": False,  # Already completed
        "final_decision": final_decision,
        "current_step": "resolution"
    }


def generate_claim_review_markdown(state: ClaimsState, priority: str, priority_reason: str) -> str:
    """Generate comprehensive markdown for Agent Inbox"""
    
    claim_id = state.get("claim_id", "N/A")
    claimant_id = state.get("claimant_id", "N/A") 
    amount = state.get("amount", 0)
    claim_type = state.get("claim_type", "N/A")
    description = state.get("description", "No description provided")
    
    risk_score = state.get("risk_score", 0.0)
    risk_reasons = state.get("risk_reasons", [])
    is_suspicious = state.get("is_suspicious", False)
    has_violations = state.get("has_contract_violations", False)
    violations = state.get("violations", [])
    
    markdown = f"""# {priority} Claim Review Required

## Claim Summary
- **Claim ID**: {claim_id}
- **Claimant**: {claimant_id}
- **Type**: {claim_type}
- **Amount**: ${amount:,.2f}
- **Priority**: {priority_reason}

## AI Risk Analysis
- **Risk Score**: {risk_score:.1%} {'🚨' if risk_score > 0.7 else '⚠️' if risk_score > 0.4 else '✅'}
- **Suspicious Activity**: {'Yes' if is_suspicious else 'No'}

"""
    
    if risk_reasons:
        markdown += "### 🔍 Risk Factors Identified\n"
        for reason in risk_reasons:
            markdown += f"- {reason}\n"
        markdown += "\n"
    
    # Contract compliance section
    markdown += f"## Contract Compliance Analysis\n"
    markdown += f"- **Violations Detected**: {'Yes' if has_violations else 'No'}\n\n"
    
    if violations:
        markdown += "### ⚠️ Contract Issues Found\n"
        for violation in violations:
            markdown += f"- {violation}\n"
        markdown += "\n"
    
    # Claim details
    markdown += f"""## Claim Details
**Description**: {description}

"""
    
    # AI recommendation
    ai_recommendation = get_ai_recommendation(state)
    markdown += f"""## 🤖 AI Recommendation
**{ai_recommendation}**

"""
    
    # Action guidance
    markdown += """## Review Actions Available
- **✅ Accept**: Approve claim as-is
- **✏️ Edit**: Modify claim details before approval  
- **💬 Respond**: Request additional information or clarification
- **❌ Deny**: Reject the claim (provide reason)

## Review Instructions
Please consider the AI analysis above along with your professional judgment. Pay special attention to any high-risk factors or contract violations identified by the system.

---
*AI Analysis completed with forensic fraud detection and semantic contract search*
"""
    
    return markdown


def get_ai_recommendation(state: ClaimsState) -> str:
    """Generate AI recommendation based on analysis"""
    
    risk_score = state.get("risk_score", 0.0)
    has_violations = state.get("has_contract_violations", False)
    is_suspicious = state.get("is_suspicious", False)
    amount = state.get("amount", 0)
    
    if has_violations and risk_score > 0.7:
        return "DENY - High fraud risk with contract violations"
    elif has_violations:
        return "REVIEW CAREFULLY - Contract violations require attention"
    elif risk_score > 0.8:
        return "INVESTIGATE - Critical fraud indicators detected"
    elif risk_score > 0.5:
        return "CAUTION - Multiple risk factors present"
    elif amount > 50000:
        return "STANDARD REVIEW - High-value claim requires verification"
    else:
        return "APPROVE - Low risk, standard processing recommended"


def process_human_response(human_response: Dict[str, Any]) -> str:
    """Process human response into final decision"""
    
    response_type = human_response.get("type", "ignore")
    
    if response_type == "accept":
        return "approved"
    elif response_type == "response":
        # Human provided feedback/questions - needs follow-up
        return "needs_more_info" 
    elif response_type == "edit":
        # Human made modifications - approved with changes
        return "approved_with_modifications"
    else:
        # Default to requiring more review
        return "pending_review"


async def resolution_node(state: ClaimsState) -> Dict[str, Any]:
    """
    Final resolution node that processes human decisions and stores outcomes.
    
    This node:
    1. Records the final decision in the database
    2. Stores claim resolution details
    3. Updates workflow status to completed
    4. Returns final state with resolution summary
    """
    from .database.resolution_db import store_claim_resolution
    
    final_decision = state.get("final_decision", "pending_review")
    claim_id = state.get("claim_id")
    
    if not claim_id:
        return {
            "resolution_status": "error",
            "resolution_summary": "Missing claim ID - cannot store resolution",
            "current_step": "error"
        }
    
    # Prepare resolution data
    resolution_data = {
        "claim_id": claim_id,
        "claimant_id": state.get("claimant_id"),
        "policy_id": state.get("policy_id"),
        "claim_type": state.get("claim_type"),
        "amount": state.get("amount", 0),
        "final_decision": final_decision,
        "risk_score": state.get("risk_score", 0.0),
        "ai_recommendation": get_ai_recommendation(state),
        "has_violations": state.get("has_contract_violations", False),
        "violations_summary": " | ".join(state.get("violations", [])),
        "risk_factors": " | ".join(state.get("risk_reasons", [])),
        "processing_notes": f"Processed through AI triage with human review. Risk score: {state.get('risk_score', 0.0):.1%}"
    }
    
    # Store resolution in database
    try:
        resolution_id = await store_claim_resolution(resolution_data)
        
        # Generate resolution summary
        if final_decision == "approved":
            summary = f"Claim {claim_id} APPROVED and stored (Resolution ID: {resolution_id})"
        elif final_decision == "approved_with_modifications": 
            summary = f"Claim {claim_id} APPROVED WITH MODIFICATIONS and stored (Resolution ID: {resolution_id})"
        elif final_decision == "needs_more_info":
            summary = f"Claim {claim_id} requires additional information (Resolution ID: {resolution_id})"
        else:
            summary = f"Claim {claim_id} pending further review (Resolution ID: {resolution_id})"
            
        return {
            "resolution_status": "completed",
            "resolution_summary": summary,
            "resolution_id": resolution_id,
            "current_step": "completed"
        }
        
    except Exception as e:
        return {
            "resolution_status": "error", 
            "resolution_summary": f"Failed to store resolution: {str(e)}",
            "current_step": "error"
        }


def should_continue_after_validation(state: ClaimsState) -> str:
    """Route based on validation results"""
    if state.get("is_valid", False):
        return "risk_analysis"
    else:
        return "resolution"  # Skip to resolution for invalid claims


def should_continue_after_triage(state: ClaimsState) -> str:
    """All claims go to resolution after human review"""
    return "resolution"


def create_claims_workflow() -> StateGraph:
    """
    Create the complete claims triage workflow with LangGraph.
    
    Workflow:
    1. validate_claim_node: LLM-based validation and cleanup
    2. analyze_risk: ReAct agent for fraud detection  
    3. analyze_contract_compliance: ReAct agent with semantic search
    4. triage_and_interrupt_node: Consolidate analysis + human review
    5. resolution_node: Store final decision and complete workflow
    """
    
    # Create the workflow graph
    workflow = StateGraph(state_schema=ClaimsState, input_schema=InputState, output_schema=ClaimsState)
    
    # Add nodes
    workflow.add_node("validate_claim", validate_claim_node)
    workflow.add_node("risk_analysis", analyze_fraud_risk)  
    workflow.add_node("contract_compliance", analyze_contract_compliance)
    workflow.add_node("triage_and_interrupt", triage_and_interrupt_node)
    workflow.add_node("resolution", resolution_node)
    
    # Define the workflow routing
    workflow.set_entry_point("validate_claim")
    
    # After validation: continue to risk analysis if valid, else go to resolution
    workflow.add_conditional_edges(
        "validate_claim",
        should_continue_after_validation,
        {
            "risk_analysis": "risk_analysis",
            "resolution": "resolution"
        }
    )
    
    # After risk analysis, always go to contract compliance
    workflow.add_edge("risk_analysis", "contract_compliance")
    
    # After contract compliance, always go to triage+interrupt
    workflow.add_edge("contract_compliance", "triage_and_interrupt")
    
    # After triage (human review), always go to resolution  
    workflow.add_conditional_edges(
        "triage_and_interrupt",
        should_continue_after_triage,
        {"resolution": "resolution"}
    )
    
    # Resolution is the final node
    workflow.add_edge("resolution", END)
    
    return workflow


def compile_claims_workflow():
    """Compile the workflow for execution"""
    workflow = create_claims_workflow()
    return workflow.compile()