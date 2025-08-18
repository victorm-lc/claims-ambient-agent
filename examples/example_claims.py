"""
Example claim data for testing the claims triage workflow.
"""
from typing import Dict, Any, List


# Example claims for testing different scenarios
EXAMPLE_CLAIMS: List[Dict[str, Any]] = [
    {
        # Low-risk standard claim
        "raw_input": {
            "claim_id": "CLM-20240101-001",
            "claimant_id": "CLM-001", 
            "policy_id": "POL-003",
            "claim_type": "auto",
            "amount": 8500.0,
            "description": "Rear-ended at traffic light, moderate damage to bumper and trunk",
            "supporting_documents": [
                {"type": "police_report", "id": "PR-2024-001"},
                {"type": "photos", "count": 5}
            ]
        }
    },
    {
        # High-risk fraud indicators
        "raw_input": {
            "claim_id": "CLM-20240102-002", 
            "claimant_id": "CLM-FRAUD",
            "policy_id": "POL-001",
            "claim_type": "property",
            "amount": 75000.0,
            "description": "Fire damage to building",
            "supporting_documents": []
        }
    },
    {
        # Contract violation - equipment rental
        "raw_input": {
            "claim_id": "CLM-20240103-003",
            "claimant_id": "CLM-002", 
            "policy_id": "POL-001",
            "claim_type": "property", 
            "amount": 25000.0,
            "description": "Tower crane rental equipment damaged during construction project, need immediate replacement",
            "supporting_documents": [
                {"type": "equipment_rental_agreement", "id": "ERA-2024-001"},
                {"type": "damage_photos", "count": 8}
            ]
        }
    },
    {
        # Medical claim with exclusions
        "raw_input": {
            "claim_id": "CLM-20240104-004",
            "claimant_id": "CLM-001",
            "policy_id": "POL-003", 
            "claim_type": "medical",
            "amount": 35000.0,
            "description": "Experimental stem cell treatment for chronic back pain following auto accident",
            "supporting_documents": [
                {"type": "medical_records", "id": "MR-2024-001"},
                {"type": "treatment_proposal", "id": "TP-2024-001"}
            ]
        }
    },
    {
        # High-value claim requiring review
        "raw_input": {
            "claim_id": "CLM-20240105-005",
            "claimant_id": "CLM-001",
            "policy_id": "POL-PREMIUM",
            "claim_type": "liability", 
            "amount": 150000.0,
            "description": "Professional liability claim for software system failure causing client data loss",
            "supporting_documents": [
                {"type": "incident_report", "id": "IR-2024-001"},
                {"type": "client_correspondence", "count": 12},
                {"type": "technical_analysis", "id": "TA-2024-001"}
            ]
        }
    },
    {
        # Invalid claim missing required fields
        "raw_input": {
            "claim_id": "",  # Missing claim ID
            "claimant_id": "CLM-002",
            "policy_id": "POL-002",
            "claim_type": "auto",
            "amount": -500.0,  # Invalid negative amount
            "description": "Damage",  # Too brief
            "supporting_documents": []
        }
    }
]


def get_example_claim(index: int = 0) -> Dict[str, Any]:
    """Get an example claim by index"""
    if 0 <= index < len(EXAMPLE_CLAIMS):
        return EXAMPLE_CLAIMS[index]
    else:
        raise IndexError(f"Example claim index {index} out of range (0-{len(EXAMPLE_CLAIMS)-1})")


def get_all_example_claims() -> List[Dict[str, Any]]:
    """Get all example claims"""
    return EXAMPLE_CLAIMS


def get_claims_by_risk_level() -> Dict[str, List[Dict[str, Any]]]:
    """Categorize example claims by expected risk level"""
    return {
        "low_risk": [EXAMPLE_CLAIMS[0]],  # Standard auto claim
        "high_risk": [EXAMPLE_CLAIMS[1], EXAMPLE_CLAIMS[2]],  # Fraud indicators, equipment violation
        "medical_exclusion": [EXAMPLE_CLAIMS[3]],  # Experimental treatment
        "high_value": [EXAMPLE_CLAIMS[4]],  # Professional liability
        "invalid": [EXAMPLE_CLAIMS[5]]  # Missing/invalid data
    }


def get_test_scenarios() -> Dict[str, Dict[str, Any]]:
    """Get test scenarios with expected outcomes"""
    return {
        "standard_approval": {
            "claim": EXAMPLE_CLAIMS[0],
            "expected_risk_score": "<0.3",
            "expected_violations": False,
            "expected_priority": "NORMAL"
        },
        "fraud_detection": {
            "claim": EXAMPLE_CLAIMS[1], 
            "expected_risk_score": ">0.7",
            "expected_violations": False,
            "expected_priority": "URGENT"
        },
        "contract_violation": {
            "claim": EXAMPLE_CLAIMS[2],
            "expected_risk_score": ">0.4", 
            "expected_violations": True,
            "expected_priority": "URGENT"
        },
        "medical_exclusion": {
            "claim": EXAMPLE_CLAIMS[3],
            "expected_risk_score": "<0.5",
            "expected_violations": True, 
            "expected_priority": "HIGH"
        },
        "validation_failure": {
            "claim": EXAMPLE_CLAIMS[5],
            "expected_valid": False,
            "expected_skip_analysis": True
        }
    }