# Claims Triage Agent - LangGraph Template

A comprehensive LangGraph template for insurance claims triage with AI-powered fraud detection, contract compliance analysis, and human-in-the-loop workflows via Agent Inbox.

## Overview

This template demonstrates how to build a production-ready claims processing system that:

- **Validates and cleans** claim data using LLM-based structured output
- **Detects fraud** using ReAct agents with forensic-level analysis
- **Checks contract compliance** with semantic search over policy documents
- **Routes ALL claims** to human reviewers with comprehensive AI analysis
- **Stores resolutions** in SQLite with full audit trail

## Architecture

```mermaid
graph TD
    A[Raw Claim Input] --> B[Validation Node]
    B --> C{Valid?}
    C -->|Yes| D[Risk Analysis Agent]
    C -->|No| H[Resolution Node]
    D --> E[Contract Compliance Agent]
    E --> F[Triage + Human Interrupt]
    F --> G[Human Review in Agent Inbox]
    G --> H[Resolution Node]
    H --> I[Stored Resolution]
```

## Key Features

### 🤖 AI-Powered Analysis
- **Elite ReAct Agents**: Forensic-level fraud detection and contract analysis
- **Semantic Contract Search**: ChromaDB vector store with OpenAI embeddings
- **Structured LLM Output**: Pydantic models ensure consistent data processing
- **Configurable Models**: Support for Anthropic Claude and OpenAI models

### 👥 Human-AI Collaboration  
- **Universal Human Review**: ALL claims get human oversight with AI context
- **Agent Inbox Integration**: Rich markdown summaries with risk scores
- **Priority Classification**: Automatic urgency levels (🔴 URGENT, 🟡 HIGH, 🟢 NORMAL)
- **Comprehensive Context**: Full AI analysis available to human reviewers

### 🗄️ Data Management
- **SQLite Databases**: Contract data, policy limits, and resolution storage
- **Vector Search**: Semantic similarity matching for contract clauses
- **Audit Trail**: Complete history of decisions and changes
- **Structured State**: TypedDict with LangGraph reducers for clean data flow

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd claims-ambient-agent

# Install dependencies
uv sync
```

### 2. Environment Setup

```bash
# Required API keys
export ANTHROPIC_API_KEY="your-key"
export OPENAI_API_KEY="your-key"
export LANGSMITH_API_KEY="your-key"  # For evaluation
```

### 3. Initialize Databases

```bash
# Initialize contract and resolution databases
python -m claims_agent.database.contracts_db
python -m claims_agent.database.resolution_db
```

### 4. Run Example

```python
from claims_agent.graph import compile_claims_workflow
from examples.example_claims import get_example_claim

# Compile the workflow
app = compile_claims_workflow()

# Get example claim
claim = get_example_claim(0)  # Standard auto claim

# Run workflow (will interrupt for human review)
config = {"configurable": {"thread_id": "demo"}}
result = await app.ainvoke(claim["raw_input"], config)
```

## Project Structure

```
claims-ambient-agent/
├── claims_agent/                 # Main package
│   ├── __init__.py
│   ├── state.py                 # TypedDict state management
│   ├── configuration.py         # Pydantic config with model selection
│   ├── graph.py                 # Main LangGraph workflow
│   ├── utils.py                 # Utility functions
│   ├── database/                # Data layer
│   │   ├── contracts_db.py      # SQLite contract/policy data
│   │   ├── vector_contracts.py  # ChromaDB semantic search
│   │   └── resolution_db.py     # Resolution storage & audit
│   └── subagents/               # AI agents
│       ├── risk_analysis.py     # Fraud detection ReAct agent
│       └── contract_compliance.py # Contract analysis ReAct agent
├── examples/
│   └── example_claims.py        # Test data with various scenarios
├── langsmith_evaluation.py      # LangSmith dataset & experiments
└── README.md
```

## Core Components

### 1. Validation Node (`graph.py`)
- LLM-based claim data validation
- Structured output with Pydantic models
- Field standardization and error detection

### 2. Risk Analysis Agent (`subagents/risk_analysis.py`)
- Forensic fraud detection specialist
- Tools: claimant history, pattern analysis, timing anomalies
- Statistical benchmarking against known fraud indicators

### 3. Contract Compliance Agent (`subagents/contract_compliance.py`)
- Semantic contract search and violation detection
- Tools: policy limits, semantic search, pre-authorization rules
- Vector similarity matching for relevant clauses

### 4. Human Interrupt (`graph.py`)
- ALL claims sent to Agent Inbox for review
- Rich markdown with AI analysis, risk scores, recommendations
- Human responses processed into final decisions

### 5. Resolution Storage (`database/resolution_db.py`)
- SQLite storage with audit trail
- Final decision tracking and statistics
- Comprehensive resolution metadata

## Example Claims

The template includes 6 example claims covering different scenarios:

1. **Standard Approval**: Low-risk auto claim
2. **Fraud Detection**: High-risk claimant with suspicious patterns  
3. **Contract Violation**: Equipment rental requiring pre-authorization
4. **Medical Exclusion**: Experimental treatment not covered
5. **High-Value Review**: Professional liability requiring attention
6. **Invalid Data**: Missing fields and validation errors

## Testing with LangSmith

```bash
# Create dataset from examples
python langsmith_evaluation.py dataset

# Run evaluation experiment
python langsmith_evaluation.py evaluate
```

### Custom Evaluators
- **Risk Score Accuracy**: Validates AI risk scoring against expectations
- **Contract Violation Detection**: Checks compliance analysis correctness  
- **Workflow Completion**: Ensures error-free execution

## Configuration

### Model Selection (`configuration.py`)
```python
validation_model: Literal[
    "anthropic/claude-3-haiku-20240307",
    "anthropic/claude-3-5-haiku-20241022", 
    "openai/gpt-4o-mini",
    "openai/gpt-3.5-turbo"
] = "anthropic/claude-3-haiku-20240307"
```

### Database Paths
- Contracts: `claims_agent/database/contracts.db`
- Resolutions: `claims_agent/database/resolutions.db`  
- Vector Store: `claims_agent/database/chroma_contracts/`

## Agent Inbox Integration

This template is designed to work seamlessly with Agent Inbox:

### Interrupt Format
```python
interrupt_data = {
    "action_request": {
        "action": "Review Claim",
        "args": {
            "claim_id": claim_id,
            "priority": priority,
            "ai_risk_score": risk_score,
            "ai_recommendation": recommendation
        }
    },
    "config": {
        "allow_ignore": False,  # All claims must be reviewed
        "allow_respond": True,
        "allow_edit": True, 
        "allow_accept": True
    },
    "description": markdown_summary
}
```

### Human Response Processing
- **Accept**: Claim approved as-is
- **Edit**: Claim approved with modifications
- **Respond**: Additional information requested
- **Default**: Requires further review

## Extension Points

### Adding New Analysis Agents
1. Create new agent in `subagents/`
2. Add tools for domain-specific analysis
3. Include in workflow graph
4. Update state management

### Custom Evaluators
1. Add evaluator function to `langsmith_evaluation.py`
2. Include in experiment configuration
3. Define success criteria

### Database Extensions
1. Add new tables to database modules
2. Create corresponding query functions
3. Update resolution storage

## Best Practices

### Functional Programming
- TypedDict for clean state management
- Pure functions for data transformations
- Immutable state updates via reducers

### Elite Prompt Engineering
- Domain expertise personas for agents
- Structured output with confidence scores
- Clear analytical frameworks and constraints

### Human-AI Collaboration
- AI provides analysis, humans make decisions
- Rich context for informed decision-making
- Audit trail for accountability

## Development

### Running Tests
```bash
# Install dev dependencies
uv sync --dev

# Run tests
pytest
```

### Code Quality
```bash
# Format code
black claims_agent/
isort claims_agent/

# Type checking
mypy claims_agent/
```

## Production Considerations

- **API Rate Limits**: Configure appropriate concurrency
- **Database Scaling**: Consider PostgreSQL for production
- **Monitoring**: Add LangSmith tracing for observability
- **Security**: Implement proper authentication and data encryption
- **Caching**: Cache vector store initialization
- **Error Handling**: Add comprehensive error recovery

## License

MIT License - See LICENSE file for details.

---

This template provides a complete foundation for building production-ready claims processing systems with AI analysis and human oversight. Customize the agents, database schema, and evaluation criteria for your specific use case.