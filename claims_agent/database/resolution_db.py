"""
SQLite database for storing claim resolutions and final decisions.
"""
import sqlite3
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path


def get_resolution_db_path() -> str:
    """Get the path to the resolutions database"""
    db_dir = Path(__file__).parent
    return str(db_dir / "resolutions.db")


def init_resolution_database():
    """Initialize the resolution database with tables"""
    db_path = get_resolution_db_path()
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Claim resolutions table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS claim_resolutions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id TEXT UNIQUE NOT NULL,
            claimant_id TEXT,
            policy_id TEXT,
            claim_type TEXT,
            amount REAL,
            final_decision TEXT NOT NULL,
            risk_score REAL DEFAULT 0.0,
            ai_recommendation TEXT,
            has_violations BOOLEAN DEFAULT FALSE,
            violations_summary TEXT,
            risk_factors TEXT,
            processing_notes TEXT,
            resolved_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Resolution audit trail table for tracking changes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS resolution_audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            claim_id TEXT NOT NULL,
            previous_decision TEXT,
            new_decision TEXT,
            changed_by TEXT DEFAULT 'system',
            change_reason TEXT,
            changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (claim_id) REFERENCES claim_resolutions (claim_id)
        )
        ''')
        
        conn.commit()
        print(f"Resolution database initialized at: {db_path}")


async def store_claim_resolution(resolution_data: Dict[str, Any]) -> int:
    """Store a claim resolution in the database"""
    
    # Run database operations in thread pool to avoid blocking
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _store_resolution_sync, resolution_data)


def _store_resolution_sync(resolution_data: Dict[str, Any]) -> int:
    """Synchronous database operation for storing resolution"""
    db_path = get_resolution_db_path()
    
    # Ensure database exists
    init_resolution_database()
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Check if resolution already exists
        cursor.execute('SELECT id, final_decision FROM claim_resolutions WHERE claim_id = ?', 
                      (resolution_data['claim_id'],))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing resolution and log audit trail
            resolution_id, previous_decision = existing
            
            cursor.execute('''
            UPDATE claim_resolutions 
            SET final_decision = ?, risk_score = ?, ai_recommendation = ?,
                has_violations = ?, violations_summary = ?, risk_factors = ?,
                processing_notes = ?, resolved_at = CURRENT_TIMESTAMP
            WHERE claim_id = ?
            ''', (
                resolution_data['final_decision'],
                resolution_data['risk_score'], 
                resolution_data['ai_recommendation'],
                resolution_data['has_violations'],
                resolution_data['violations_summary'],
                resolution_data['risk_factors'],
                resolution_data['processing_notes'],
                resolution_data['claim_id']
            ))
            
            # Log audit trail
            cursor.execute('''
            INSERT INTO resolution_audit 
            (claim_id, previous_decision, new_decision, change_reason)
            VALUES (?, ?, ?, ?)
            ''', (
                resolution_data['claim_id'],
                previous_decision,
                resolution_data['final_decision'],
                f"Resolution updated via workflow"
            ))
            
        else:
            # Insert new resolution
            cursor.execute('''
            INSERT INTO claim_resolutions 
            (claim_id, claimant_id, policy_id, claim_type, amount, final_decision,
             risk_score, ai_recommendation, has_violations, violations_summary,
             risk_factors, processing_notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                resolution_data['claim_id'],
                resolution_data['claimant_id'],
                resolution_data['policy_id'],
                resolution_data['claim_type'],
                resolution_data['amount'],
                resolution_data['final_decision'],
                resolution_data['risk_score'],
                resolution_data['ai_recommendation'],
                resolution_data['has_violations'],
                resolution_data['violations_summary'],
                resolution_data['risk_factors'],
                resolution_data['processing_notes']
            ))
            
            resolution_id = cursor.lastrowid
        
        conn.commit()
        return resolution_id


def get_claim_resolution(claim_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve a claim resolution by claim ID"""
    db_path = get_resolution_db_path()
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM claim_resolutions WHERE claim_id = ?', (claim_id,))
        result = cursor.fetchone()
        
        if result:
            return dict(result)
        return None


def get_resolution_stats() -> Dict[str, Any]:
    """Get statistics about claim resolutions"""
    db_path = get_resolution_db_path()
    
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Total resolutions
        cursor.execute('SELECT COUNT(*) FROM claim_resolutions')
        total_resolutions = cursor.fetchone()[0]
        
        # Decisions breakdown
        cursor.execute('''
        SELECT final_decision, COUNT(*) as count
        FROM claim_resolutions 
        GROUP BY final_decision
        ORDER BY count DESC
        ''')
        decision_breakdown = dict(cursor.fetchall())
        
        # Average risk score
        cursor.execute('SELECT AVG(risk_score) FROM claim_resolutions WHERE risk_score > 0')
        avg_risk_score = cursor.fetchone()[0] or 0.0
        
        # High-risk claims (>0.7 risk score)
        cursor.execute('SELECT COUNT(*) FROM claim_resolutions WHERE risk_score > 0.7')
        high_risk_count = cursor.fetchone()[0]
        
        # Violations detected
        cursor.execute('SELECT COUNT(*) FROM claim_resolutions WHERE has_violations = 1')
        violations_count = cursor.fetchone()[0]
        
        return {
            "total_resolutions": total_resolutions,
            "decision_breakdown": decision_breakdown,
            "average_risk_score": round(avg_risk_score, 3),
            "high_risk_claims": high_risk_count,
            "violations_detected": violations_count
        }


# Initialize database when module is imported
if __name__ == "__main__":
    init_resolution_database()