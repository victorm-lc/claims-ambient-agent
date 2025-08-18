"""
Simple ChromaDB vector store for semantic contract search.
"""
from typing import List, Dict, Any
from pathlib import Path
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document


def get_vector_db_path() -> str:
    """Get the path to the vector database"""
    db_dir = Path(__file__).parent
    return str(db_dir / "chroma_contracts")


def init_contract_vector_store() -> Chroma:
    """Initialize ChromaDB with sample contract clauses"""
    
    # Sample contract clauses
    contract_documents = [
        Document(
            page_content="Equipment rental including cranes, lifts, hoists, and specialized machinery requires pre-authorization for amounts exceeding $5,000. Unauthorized equipment rental claims will be denied.",
            metadata={"clause_type": "equipment_exclusion", "severity": "high", "amount_threshold": 5000}
        ),
        Document(
            page_content="For construction policies, heavy equipment including tower cranes, mobile cranes, boom lifts, and excavators must receive written approval before rental.",
            metadata={"clause_type": "construction_equipment", "severity": "high", "policy_type": "construction"}
        ),
        Document(
            page_content="Experimental treatments, investigational procedures, and treatments not approved by FDA are excluded from coverage. Cosmetic procedures are excluded unless medically necessary.",
            metadata={"clause_type": "medical_exclusion", "severity": "high"}
        ),
        Document(
            page_content="Flood damage, earthquake damage, and acts of nature require separate coverage. Standard policies exclude water damage from natural flooding.",
            metadata={"clause_type": "natural_disaster", "severity": "critical"}
        ),
        Document(
            page_content="Racing activities, speed contests, and vehicle modifications for performance enhancement void auto coverage. Commercial use of personal vehicles requires separate policy.",
            metadata={"clause_type": "auto_exclusion", "severity": "medium"}
        ),
        Document(
            page_content="Claims exceeding $50,000 require manager review and documentation. Claims over $100,000 require adjuster investigation.",
            metadata={"clause_type": "high_value_claims", "severity": "medium", "amount_threshold": 50000}
        ),
        Document(
            page_content="Professional liability and errors & omissions coverage requires separate endorsement. Cyber liability incidents require immediate notification.",
            metadata={"clause_type": "professional_liability", "severity": "high"}
        ),
        Document(
            page_content="Rental car reimbursement is limited to $40 per day for standard policies. Luxury vehicle rentals require pre-authorization.",
            metadata={"clause_type": "rental_limits", "severity": "low"}
        )
    ]
    
    # Initialize ChromaDB with OpenAI embeddings
    embeddings = OpenAIEmbeddings()
    vectorstore = Chroma.from_documents(
        documents=contract_documents,
        embedding=embeddings,
        persist_directory=get_vector_db_path()
    )
    
    print(f"Contract vector store initialized with {len(contract_documents)} clauses")
    return vectorstore


def search_contracts(query: str, vectorstore: Chroma, k: int = 3) -> List[Dict[str, Any]]:
    """Search contracts using semantic similarity"""
    
    results = vectorstore.similarity_search_with_score(query, k=k)
    
    matches = []
    for doc, score in results:
        matches.append({
            "content": doc.page_content,
            "metadata": doc.metadata,
            "similarity_score": score
        })
    
    return matches