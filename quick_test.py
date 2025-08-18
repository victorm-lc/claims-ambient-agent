#!/usr/bin/env python3
"""Quick test to validate imports work."""

try:
    print("Testing imports...")
    
    # Test basic imports
    from claims_agent import compile_claims_workflow, ClaimsState
    print("✅ Core imports work")
    
    # Test configuration
    from claims_agent.configuration import load_config
    config = load_config()
    print(f"✅ Configuration works: {config.validation_model}")
    
    # Test example claims
    from examples.example_claims import get_example_claim
    claim = get_example_claim(0)
    print("✅ Example claims work")
    
    # Test workflow compilation
    app = compile_claims_workflow()
    print("✅ Workflow compilation works")
    
    print("\n🎉 All basic imports and setup working!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()