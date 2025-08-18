"""
Contract compliance ReAct agent with database query tools.
"""
from typing import Dict, Any, List
from langgraph.prebuilt import create_react_agent
from langchain.tools import tool
from ..utils import load_chat_model
from pydantic import BaseModel
import sqlite3
from ..state import ClaimsState
from ..configuration import ClaimsAgentConfig
from langchain_core.runnables import RunnableConfig


class ContractViolation(BaseModel):
    """A specific contract violation"""
    violation_type: str
    description: str
    severity: str  # "low", "medium", "high"


class ComplianceAnalysis(BaseModel):
    """Structured output for contract compliance analysis"""
    is_compliant: bool
    violations: List[ContractViolation] = []
    pre_authorization_required: bool = False
    analysis_summary: str
    confidence_score: float  # 0.0 to 1.0


@tool
def query_policy_limits(policy_id: str, claim_type: str) -> str:
    """
    Query the contracts database for policy limits and coverage details.
    
    Args:
        policy_id: The policy identifier to look up
        claim_type: Type of claim (auto, property, medical, etc.)
        
    Returns:
        JSON string with policy limits and coverage details
    """
    from ..database.contracts_db import query_policy_coverage
    
    try:
        coverage = query_policy_coverage(policy_id, claim_type)
        
        if not coverage:
            return f"No coverage found for policy {policy_id} and claim type {claim_type}"
        
        return f"Policy {policy_id} - {claim_type} coverage found: Limit=${coverage['coverage_limit']:,.2f}, Deductible=${coverage['deductible']:,.2f}, Policy Type={coverage['policy_type']}, Additional Info={coverage.get('additional_info', 'None')}"
        
    except Exception as e:
        return f"Database error querying policy limits: {str(e)}"


@tool 
def semantic_contract_search(description: str, claim_type: str) -> str:
    """
    Perform semantic search on contract clauses based on claim description.
    
    Args:
        description: Claim description to search against
        claim_type: Type of claim for context
        
    Returns:
        String with relevant contract clauses and restrictions
    """
    from ..database.vector_contracts import init_contract_vector_store, search_contracts
    
    try:
        # Initialize vector store (in production, this would be cached)
        vectorstore = init_contract_vector_store()
        
        # Create search query combining description and claim type
        search_query = f"{description} {claim_type} exclusions restrictions requirements"
        
        # Perform semantic search
        matches = search_contracts(search_query, vectorstore, k=3)
        
        if not matches:
            return "No relevant contract clauses found for this claim description"
        
        found_clauses = []
        for match in matches:
            severity = match['metadata'].get('severity', 'medium').upper()
            clause_type = match['metadata'].get('clause_type', 'general')
            threshold = match['metadata'].get('amount_threshold', 0)
            
            threshold_text = f" (>${threshold:,.2f}+ threshold)" if threshold > 0 else ""
            similarity = f"(Relevance: {1-match['similarity_score']:.2%})"
            
            found_clauses.append(f"{severity} - {clause_type.replace('_', ' ').title()}: {match['content']}{threshold_text} {similarity}")
        
        return " | ".join(found_clauses)
        
    except Exception as e:
        return f"Vector search error: {str(e)}"


@tool
def query_preauth_requirements(policy_id: str, claim_type: str, amount: float) -> str:
    """
    Query pre-authorization requirements for this claim.
    
    Args:
        policy_id: The policy identifier
        claim_type: Type of claim
        amount: Claim amount to check against thresholds
        
    Returns:
        String with pre-authorization requirements
    """
    from ..database.contracts_db import query_preauth_requirements
    
    try:
        preauth_rules = query_preauth_requirements(policy_id, claim_type, amount)
        
        if not preauth_rules:
            return f"No pre-authorization required for {claim_type} claim of ${amount:,.2f}"
        
        requirements = []
        for rule in preauth_rules:
            threshold = f"${rule['threshold_amount']:,.2f}+" if rule['threshold_amount'] else "Any amount"
            requirements.append(f"PREAUTH REQUIRED: {rule['description']} (Threshold: {threshold})")
        
        return " | ".join(requirements)
        
    except Exception as e:
        return f"Database error querying pre-auth requirements: {str(e)}"


async def analyze_contract_compliance(state: ClaimsState, config: RunnableConfig) -> Dict[str, Any]:
    """
    ReAct agent that analyzes claim compliance using database query tools.
    """
    
    configurable = config.get("configurable", {})
    
    # Initialize the analysis model
    llm = load_chat_model(configurable.get("main_model"))
    
    # Create tools for the agent
    tools = [query_policy_limits, semantic_contract_search, query_preauth_requirements]
    
    # Get ReAct prompt from hub or create custom
    prompt_template = f"""
You are an elite Contract Compliance Analyst with forensic-level expertise in insurance policy interpretation and violation detection. Your mission is to conduct a comprehensive compliance audit of the submitted claim against contractual obligations.

## OBJECTIVE
Determine if the claim violates any contractual terms, requires pre-authorization, or falls outside policy coverage. Provide actionable compliance determination with specific violation details and remediation pathways.

## DOMAIN EXPERTISE
- Insurance contract law and policy interpretation
- Pre-authorization protocols and exception handling  
- Coverage exclusions and limitation analysis
- Risk-based compliance scoring methodologies

## ANALYTICAL FRAMEWORK

### CLAIM UNDER REVIEW
```
Claim ID: {state.get("claim_id")}
Policy ID: {state.get("policy_id")}  
Claim Type: {state.get("claim_type")}
Amount: ${state.get("amount"):,.2f}
Description: {state.get("description")}
```

### COMPLIANCE INVESTIGATION PROTOCOL

**Phase 1: Coverage Verification**
- Query policy limits and coverage scope for this claim type
- Verify claim amount against contractual limits
- Check deductible and co-payment requirements

**Phase 2: Semantic Contract Analysis** 
- Use semantic search to find relevant contract clauses
- Identify exclusions and restrictions based on claim description
- Flag pre-authorization triggers and high-risk categories

**Phase 3: Violation Assessment**
- Map findings to specific contract clauses
- Assign violation severity (LOW/MEDIUM/HIGH)
- Calculate compliance confidence score

## TOOLS AVAILABLE
You have access to query_policy_limits, semantic_contract_search, and query_preauth_requirements tools. Use semantic_contract_search to find relevant contract clauses based on the claim description.

## OUTPUT FORMAT
Provide your analysis in this structure:

**COMPLIANCE STATUS**: [COMPLIANT/NON-COMPLIANT]

**VIOLATION SUMMARY**: 
[If violations found, list each with severity level]

**PRE-AUTHORIZATION STATUS**: 
[Required/Not Required - with justification]

**CONFIDENCE SCORE**: [0.0-1.0 with reasoning]

**RECOMMENDED ACTION**: 
[Approve/Deny/Request Additional Documentation/Require Pre-Auth]

## CONSTRAINTS
- Be definitive when evidence is clear, cautious when ambiguous
- Always explain the contractual basis for determinations  
- Flag edge cases requiring human specialist review
- Maintain objectivity - focus on contract terms, not claim merit
"""
    
    # Create ReAct agent
    agent = create_react_agent(model=llm, tools=tools, prompt=prompt_template, config_schema=ClaimsAgentConfig, state_schema=ClaimsState)
    
    return agent