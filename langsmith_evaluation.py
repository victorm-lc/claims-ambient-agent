"""
LangSmith dataset creation and experiment evaluation for claims triage workflow.
"""
import asyncio
import os
from typing import Dict, Any, List
from langsmith import Client
from examples.example_claims import get_all_example_claims, get_test_scenarios
from claims_agent.graph import compile_claims_workflow
from claims_agent.database.contracts_db import init_contracts_database
from claims_agent.database.resolution_db import init_resolution_database


# Initialize LangSmith client
client = Client()

DATASET_NAME = "claims-triage-evaluation"
DATASET_DESCRIPTION = "Insurance claims for testing triage workflow with fraud detection and contract compliance"


def create_claims_dataset():
    """
    Create a LangSmith dataset from the example claims data.
    """
    print("Creating LangSmith dataset...")
    
    # Get all example claims
    example_claims = get_all_example_claims()
    test_scenarios = get_test_scenarios()
    
    try:
        # Check if dataset already exists
        existing_datasets = list(client.list_datasets(dataset_name=DATASET_NAME))
        if existing_datasets:
            print(f"Dataset '{DATASET_NAME}' already exists. Using existing dataset.")
            return existing_datasets[0]
        
        # Create new dataset
        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description=DATASET_DESCRIPTION
        )
        
        print(f"Created dataset with ID: {dataset.id}")
        
        # Prepare examples for LangSmith
        examples = []
        
        for i, claim_data in enumerate(example_claims):
            # Find corresponding test scenario
            scenario_name = f"example_{i}"
            expected_outputs = {}
            
            # Map to test scenarios if available
            for scenario_key, scenario_data in test_scenarios.items():
                if scenario_data["claim"] == claim_data:
                    scenario_name = scenario_key
                    expected_outputs = {
                        k: v for k, v in scenario_data.items() 
                        if k.startswith("expected_")
                    }
                    break
            
            example = {
                "inputs": claim_data["raw_input"],
                "outputs": expected_outputs,
                "metadata": {
                    "scenario": scenario_name,
                    "claim_type": claim_data["raw_input"].get("claim_type", "unknown"),
                    "amount": claim_data["raw_input"].get("amount", 0),
                    "risk_category": get_risk_category(claim_data["raw_input"])
                }
            }
            examples.append(example)
        
        # Upload examples to dataset
        client.create_examples(
            dataset_id=dataset.id,
            examples=examples
        )
        
        print(f"Added {len(examples)} examples to dataset")
        return dataset
        
    except Exception as e:
        print(f"Error creating dataset: {str(e)}")
        raise


def get_risk_category(claim_input: Dict[str, Any]) -> str:
    """Categorize claim by expected risk level for metadata"""
    claimant_id = claim_input.get("claimant_id", "")
    amount = claim_input.get("amount", 0)
    description = claim_input.get("description", "").lower()
    
    if claimant_id == "CLM-FRAUD":
        return "high_risk_fraud"
    elif amount < 0 or not claim_input.get("claim_id"):
        return "invalid"
    elif amount > 100000:
        return "high_value"
    elif "experimental" in description or "stem cell" in description:
        return "medical_exclusion"
    elif "crane" in description or "equipment" in description:
        return "contract_violation"
    else:
        return "standard"


async def claims_triage_target(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Target function for LangSmith evaluation.
    This function will be called for each example in the dataset.
    """
    
    # Initialize databases (in production these would be persistent)
    init_contracts_database()
    init_resolution_database()
    
    # Compile workflow
    app = compile_claims_workflow()
    
    # Configure the workflow execution
    config = {
        "configurable": {
            "thread_id": f"eval_{inputs.get('claim_id', 'unknown')}",
            "analysis_model": "anthropic/claude-3-haiku-20240307",
            "validation_model": "anthropic/claude-3-haiku-20240307"
        }
    }
    
    try:
        # Execute the workflow
        # Note: This will include the human interrupt, which will pause execution in production
        # For evaluation, we'll need to handle this differently
        final_state = await app.ainvoke(inputs, config)
        
        return {
            "risk_score": final_state.get("risk_score", 0.0),
            "is_suspicious": final_state.get("is_suspicious", False),
            "has_contract_violations": final_state.get("has_contract_violations", False),
            "violations": final_state.get("violations", []),
            "risk_reasons": final_state.get("risk_reasons", []),
            "final_decision": final_state.get("final_decision", "pending"),
            "resolution_status": final_state.get("resolution_status", "unknown"),
            "ai_recommendation": final_state.get("ai_recommendation", ""),
            "current_step": final_state.get("current_step", "unknown")
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "risk_score": 0.0,
            "is_suspicious": False,
            "has_contract_violations": False,
            "violations": [],
            "risk_reasons": [f"Error: {str(e)}"],
            "final_decision": "error",
            "resolution_status": "error",
            "current_step": "error"
        }


def risk_score_evaluator(run, example) -> Dict[str, Any]:
    """
    Custom evaluator for risk score accuracy.
    """
    try:
        outputs = run.outputs or {}
        expected = example.outputs or {}
        
        actual_risk_score = outputs.get("risk_score", 0.0)
        expected_risk_str = expected.get("expected_risk_score", "")
        
        if not expected_risk_str:
            return {"key": "risk_score_evaluator", "score": None, "comment": "No expected risk score provided"}
        
        # Parse expected risk score (e.g., ">0.7", "<0.3")
        if expected_risk_str.startswith(">"):
            threshold = float(expected_risk_str[1:])
            correct = actual_risk_score > threshold
            comment = f"Expected >{threshold}, got {actual_risk_score:.3f}"
        elif expected_risk_str.startswith("<"):
            threshold = float(expected_risk_str[1:])
            correct = actual_risk_score < threshold
            comment = f"Expected <{threshold}, got {actual_risk_score:.3f}"
        else:
            return {"key": "risk_score_evaluator", "score": None, "comment": "Invalid expected format"}
        
        return {
            "key": "risk_score_evaluator",
            "score": 1.0 if correct else 0.0,
            "comment": comment
        }
        
    except Exception as e:
        return {"key": "risk_score_evaluator", "score": 0.0, "comment": f"Evaluation error: {str(e)}"}


def contract_violations_evaluator(run, example) -> Dict[str, Any]:
    """
    Custom evaluator for contract violations detection.
    """
    try:
        outputs = run.outputs or {}
        expected = example.outputs or {}
        
        actual_violations = outputs.get("has_contract_violations", False)
        expected_violations = expected.get("expected_violations", None)
        
        if expected_violations is None:
            return {"key": "contract_violations_evaluator", "score": None, "comment": "No expected violations provided"}
        
        correct = actual_violations == expected_violations
        comment = f"Expected {expected_violations}, got {actual_violations}"
        
        return {
            "key": "contract_violations_evaluator", 
            "score": 1.0 if correct else 0.0,
            "comment": comment
        }
        
    except Exception as e:
        return {"key": "contract_violations_evaluator", "score": 0.0, "comment": f"Evaluation error: {str(e)}"}


def workflow_completion_evaluator(run, example) -> Dict[str, Any]:
    """
    Evaluator to check if workflow completes without errors.
    """
    try:
        outputs = run.outputs or {}
        
        has_error = "error" in outputs
        resolution_status = outputs.get("resolution_status", "")
        current_step = outputs.get("current_step", "")
        
        # Workflow should complete successfully
        completed_successfully = (
            not has_error and 
            resolution_status in ["completed", "error"] and  # error status is OK for invalid claims
            current_step in ["completed", "error", "resolution"]
        )
        
        comment = f"Status: {resolution_status}, Step: {current_step}, Error: {has_error}"
        
        return {
            "key": "workflow_completion_evaluator",
            "score": 1.0 if completed_successfully else 0.0,
            "comment": comment
        }
        
    except Exception as e:
        return {"key": "workflow_completion_evaluator", "score": 0.0, "comment": f"Evaluation error: {str(e)}"}


def run_claims_evaluation():
    """
    Run evaluation experiment on the claims dataset.
    """
    print("Running LangSmith evaluation experiment...")
    
    # Create dataset if it doesn't exist
    dataset = create_claims_dataset()
    
    # Define evaluators
    evaluators = [
        risk_score_evaluator,
        contract_violations_evaluator,
        workflow_completion_evaluator
    ]
    
    # Run evaluation
    experiment_results = client.evaluate(
        target=claims_triage_target,
        data=DATASET_NAME,
        evaluators=evaluators,
        experiment_prefix="claims-triage-eval",
        max_concurrency=2,  # Limit concurrency to avoid overwhelming the workflow
        metadata={
            "version": "1.0.0",
            "workflow": "claims-triage",
            "features": ["fraud_detection", "contract_compliance", "human_interrupt"],
            "models": ["claude-3-haiku", "openai-embeddings"]
        }
    )
    
    print(f"Evaluation completed! Experiment URL: {experiment_results.experiment_url}")
    return experiment_results


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "dataset":
        # Create dataset only
        dataset = create_claims_dataset()
        print(f"Dataset created: {dataset.id}")
    elif len(sys.argv) > 1 and sys.argv[1] == "evaluate":
        # Run evaluation
        results = run_claims_evaluation()
        print(f"Evaluation results: {results}")
    else:
        print("Usage:")
        print("  python langsmith_evaluation.py dataset   # Create dataset only")
        print("  python langsmith_evaluation.py evaluate  # Run full evaluation")
        print("")
        print("Creating dataset and running evaluation...")
        results = run_claims_evaluation()
        print(f"Evaluation completed: {results.experiment_url}")