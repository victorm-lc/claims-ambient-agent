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
- **Validation & Cleanup Node**: Validate claim structure and required fields using LLM-based validation with structured output
- **Risk Analysis Subagent**: ReAct agent with forensic fraud detection tools that query claimant history, analyze patterns, and check timing anomalies. Generates risk scores and fraud indicators.
- **Contract Compliance Subagent**: ReAct agent with semantic contract search using ChromaDB vector store. Searches contract clauses using embeddings to find relevant exclusions and pre-authorization requirements.
- **Triage Decision Node**: Consolidate all AI analysis results (risk scores, contract violations, fraud indicators) and format for human review.
- **Human Interrupt (All Claims)**: ALL claims get routed to Agent Inbox with complete AI analysis as context. Humans make final decisions with AI insights.
- **Resolution Node**: Process human decisions and store final outcomes in SQLite database.

### Phase 4: Agent Inbox Integration
- **Human-in-the-Loop for All Claims**: Every claim goes through human review with AI analysis as context
- Ensure we implement human interrupt with Interrupt and adhere to the following Agent Inbox schema:
  - `action_request`: Action name and claim details with AI risk scores
  - `config`: Allow response, ignore, edit, accept permissions
  - `description`: Comprehensive markdown-formatted claim summary including:
    - Risk analysis with fraud indicators and confidence scores
    - Contract compliance violations and semantic search results
    - Pre-authorization requirements and policy limits
    - AI-generated priority recommendations
- Handle human responses (accept, ignore, response, edit) with Command and Resume.

### Phase 5: Business Logic Implementation
- **Elite ReAct Agents**: Forensic-level fraud detection and contract compliance analysis
- **Semantic Contract Search**: ChromaDB vector store with OpenAI embeddings for contract clause matching
- **Configurable Risk Scoring**: Statistical pattern analysis and fraud indicator detection
- **Human-AI Collaboration**: AI provides analysis, humans make final decisions with full context


### Phase 6: Documentation & Examples
- Update README with setup and usage instructions
- Create example claim data for testing to test our agent with LangSmith Experiments  (https://docs.smith.langchain.com/evaluation/how_to_guides/manage_datasets_programmatically) 
- Define Evaluators (https://docs.smith.langchain.com/evaluation/how_to_guides/evaluate_llm_application))
- Run Experiments
- Document Agent Inbox configuration requirements
- Add workflow diagrams and architecture documentation

## Key Technical Decisions
- **Human-in-the-Loop**: ALL claims require human review with AI analysis as context
- **ReAct Agents**: Elite fraud detection and contract compliance using tool-based reasoning
- **Vector Search**: Semantic contract search using ChromaDB and OpenAI embeddings
- **LLM Integration**: Configurable models via init_chat_model (Anthropic/OpenAI)
- **State Management**: Simple TypedDict with LangGraph reducers for functional updates
- **Integration**: Direct interrupt() function calls to Agent Inbox schema

## Deliverables
1. **Human-AI Collaborative Claims Processing**: All claims reviewed by humans with comprehensive AI analysis
2. **Elite ReAct Agents**: Forensic fraud detection and semantic contract compliance agents
3. **Agent Inbox Integration**: Full human-in-the-loop workflow with rich AI context
4. **Vector-Based Contract Search**: Semantic search of contract clauses using embeddings
5. **Configurable LLM Pipeline**: Support for multiple model providers and configurations
6. **Template Architecture**: Reusable pattern for claims processing with human oversight