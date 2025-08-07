# Claims Ambient Agent - LangGraph Template Plan

## Project Overview
Create a LangGraph-based claims triage agent that identifies suspicious claims and contract violations, surfacing them through Agent Inbox for human review.

## Implementation Plan

### Phase 1: Project Setup & Dependencies
- Create proper project structure with functional programming patterns
- Set up configuration management for different environments

### Phase 2: Core Data Models & State Management
- Define `ClaimsState` TypedDict for workflow state
- Create Pydantic models for claim data validation
- Implement `HumanInterrupt` and `HumanResponse` schemas per Agent Inbox requirements (see @agent_inbox_readme.md for implementation details)
- Build functional state transformation utilities

### Phase 3: Create LangGraph Application
- **Validation & Cleanup Node**: Validate claim structure and required fields, extract the information we care about
- **Risk Analysis Node**: Analyze claims for suspicious patterns and fraud indicators. If suspicious flag this in state in some way
- **Contract Compliance Node**: Check for potential contract violations to ensure that they are allowed to make the claim (for example a claim submission to repair a telephone wire and they expense crane usage but the contract explicity states they do not get reimbursed for crane usage without prior authorization or pre authorization) If suspicious flag this in state in some way.
- **Triage Decision Node**: Determine if human review is needed based on risk flags raised by risk analysis and contract compliance nodes.
- **Conditional Edge After Triage Node**: If anything suspicious that we want a human to review we will route to a human interrupt, if not go resolution_storage node.
- **Resolution Node**: Store decision made and resolution in database (will be a sqllite db in the repo for this simple template)

### Phase 4: Agent Inbox Integration
- Ensure we implement human interrupt with Interrupt and adhere to the following Agent Inbox schema:
  - `action_request`: Action name and claim details
  - `config`: Allow response, ignore, edit, accept permissions
  - `description`: Markdown-formatted claim summary and risk analysis
- Handle human responses (accept, ignore, response, edit) with Command and Resume.

### Phase 5: Business Logic Implementation
- Create configurable risk scoring algorithms
- Implement fraud detection patterns
- Add contract violation detection rules
- Build claim prioritization logic


### Phase 6: Documentation & Examples
- Update README with setup and usage instructions
- Create example claim data for testing to test our agent with LangSmith Experiments  (https://docs.smith.langchain.com/evaluation/how_to_guides/manage_datasets_programmatically) 
- Define Evaluators (https://docs.smith.langchain.com/evaluation/how_to_guides/evaluate_llm_application))
- Run Experiments
- Document Agent Inbox configuration requirements
- Add workflow diagrams and architecture documentation

## Key Technical Decisions
- **Architecture**: Functional API with pure functions for easier testing
- **State Management**: Immutable state updates with TypedDict
- **Error Handling**: Functional Result types instead of exceptions
- **Integration**: Direct interrupt() function calls to Agent Inbox schema
- **Testing**: Comprehensive unit and integration test coverage

## Deliverables
1. Complete LangGraph workflow for claims triage
2. Agent Inbox compatible human interrupt integration
3. Configurable risk analysis and fraud detection
4. Comprehensive test suite
5. Documentation and usage examples