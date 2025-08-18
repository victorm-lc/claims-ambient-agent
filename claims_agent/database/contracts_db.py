"""
SQLite database setup and management for contract compliance data.
"""
import sqlite3
import os
from typing import Dict, Any, List, Optional
from pathlib import Path


def get_db_path() -> str:
    """Get the path to the contracts database"""
    db_dir = Path(__file__).parent
    return str(db_dir / "contracts.db")


def init_contracts_database():
    """Initialize the contracts database with sample data"""
    db_path = get_db_path()
    
    # Create database and tables
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        
        # Policies table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS policies (
            policy_id TEXT PRIMARY KEY,
            policy_holder TEXT NOT NULL,
            policy_type TEXT NOT NULL,
            effective_date TEXT NOT NULL,
            expiration_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active'
        )
        ''')
        
        # Coverage limits table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS coverage_limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id TEXT NOT NULL,
            claim_type TEXT NOT NULL,
            coverage_limit REAL NOT NULL,
            deductible REAL NOT NULL,
            additional_info TEXT,
            FOREIGN KEY (policy_id) REFERENCES policies (policy_id)
        )
        ''')
        
        # Exclusions table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS exclusions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id TEXT,
            exclusion_type TEXT NOT NULL,
            keyword TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL DEFAULT 'medium',
            pre_auth_required BOOLEAN DEFAULT FALSE,
            amount_threshold REAL DEFAULT 0
        )
        ''')
        
        # Pre-authorization rules table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS preauth_rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_id TEXT,
            claim_type TEXT,
            rule_type TEXT NOT NULL,
            threshold_amount REAL,
            description TEXT NOT NULL,
            required BOOLEAN DEFAULT TRUE
        )
        ''')
        
        # Sample data - Policies
        policies_data = [
            ('POL-001', 'ABC Construction', 'commercial', '2024-01-01', '2024-12-31', 'active'),
            ('POL-002', 'Tech Startup LLC', 'business', '2024-01-01', '2024-12-31', 'active'),
            ('POL-003', 'John Doe', 'personal', '2024-01-01', '2024-12-31', 'active'),
            ('POL-PREMIUM', 'Enterprise Corp', 'premium', '2024-01-01', '2024-12-31', 'active')
        ]
        
        cursor.executemany('''
        INSERT OR REPLACE INTO policies 
        (policy_id, policy_holder, policy_type, effective_date, expiration_date, status)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', policies_data)
        
        # Sample data - Coverage limits
        coverage_data = [
            # POL-001 (Construction)
            ('POL-001', 'property', 250000, 2500, '{"equipment_rental": true, "crane_coverage": "preauth_required"}'),
            ('POL-001', 'auto', 75000, 1000, '{"rental_car_daily": 50}'),
            ('POL-001', 'liability', 1000000, 5000, '{"professional": true}'),
            
            # POL-002 (Tech Startup)  
            ('POL-002', 'property', 100000, 1000, '{"cyber_coverage": true}'),
            ('POL-002', 'auto', 50000, 500, '{"rental_car_daily": 40}'),
            ('POL-002', 'liability', 500000, 2500, '{"errors_omissions": true}'),
            
            # POL-003 (Personal)
            ('POL-003', 'property', 150000, 1000, '{"flood_excluded": true}'),
            ('POL-003', 'auto', 30000, 500, '{"rental_car_daily": 35}'),
            ('POL-003', 'medical', 25000, 250, '{"experimental_excluded": true}'),
            
            # POL-PREMIUM (Enterprise)
            ('POL-PREMIUM', 'property', 5000000, 10000, '{"all_equipment": true}'),
            ('POL-PREMIUM', 'auto', 200000, 1000, '{"rental_car_daily": 100}'),
            ('POL-PREMIUM', 'liability', 10000000, 25000, '{"worldwide_coverage": true}')
        ]
        
        cursor.executemany('''
        INSERT OR REPLACE INTO coverage_limits 
        (policy_id, claim_type, coverage_limit, deductible, additional_info)
        VALUES (?, ?, ?, ?, ?)
        ''', coverage_data)
        
        # Sample data - Exclusions
        exclusions_data = [
            # General exclusions
            (None, 'equipment', 'crane', 'Equipment rental (cranes, lifts) requires pre-authorization for amounts >$5,000', 'high', True, 5000),
            (None, 'medical', 'experimental', 'Experimental treatments and procedures are excluded from coverage', 'high', False, 0),
            (None, 'auto', 'racing', 'Racing activities and modifications excluded from auto coverage', 'medium', False, 0),
            (None, 'property', 'flood', 'Flood damage requires separate flood insurance policy', 'high', False, 0),
            (None, 'property', 'earthquake', 'Earthquake damage excluded without earthquake rider', 'high', False, 0),
            (None, 'property', 'war', 'War and terrorism damage excluded from standard coverage', 'critical', False, 0),
            (None, 'auto', 'commercial', 'Commercial use excluded from personal auto policies', 'high', False, 0),
            (None, 'medical', 'cosmetic', 'Cosmetic procedures excluded unless medically necessary', 'medium', False, 0),
            
            # Policy-specific exclusions
            ('POL-003', 'property', 'business', 'Home business activities excluded from personal policy', 'medium', False, 0),
            ('POL-002', 'liability', 'product', 'Product liability requires separate endorsement', 'high', True, 10000)
        ]
        
        cursor.executemany('''
        INSERT OR REPLACE INTO exclusions 
        (policy_id, exclusion_type, keyword, description, severity, pre_auth_required, amount_threshold)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', exclusions_data)
        
        # Sample data - Pre-authorization rules
        preauth_data = [
            # General rules
            (None, 'property', 'high_value', 50000, 'Claims over $50,000 require manager pre-authorization', True),
            (None, 'medical', 'specialty', 15000, 'Specialty medical treatments require pre-authorization', True),
            (None, 'auto', 'total_loss', 25000, 'Total loss claims require adjuster pre-authorization', True),
            
            # Policy-specific rules
            ('POL-001', 'property', 'equipment', 5000, 'Construction equipment claims require pre-authorization', True),
            ('POL-002', 'liability', 'cyber', 10000, 'Cyber liability claims require security assessment', True),
            ('POL-PREMIUM', 'any', 'expedited', 100000, 'Premium policy holders get expedited processing', False)
        ]
        
        cursor.executemany('''
        INSERT OR REPLACE INTO preauth_rules 
        (policy_id, claim_type, rule_type, threshold_amount, description, required)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', preauth_data)
        
        conn.commit()
        print(f"Contracts database initialized at: {db_path}")


def query_policy_coverage(policy_id: str, claim_type: str) -> Optional[Dict[str, Any]]:
    """Query coverage limits for a specific policy and claim type"""
    db_path = get_db_path()
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT cl.*, p.policy_type, p.policy_holder
        FROM coverage_limits cl
        JOIN policies p ON cl.policy_id = p.policy_id
        WHERE cl.policy_id = ? AND cl.claim_type = ? AND p.status = 'active'
        ''', (policy_id, claim_type))
        
        result = cursor.fetchone()
        if result:
            return dict(result)
        return None


def query_exclusions(policy_id: str, description: str) -> List[Dict[str, Any]]:
    """Query exclusions that might apply to a claim"""
    db_path = get_db_path()
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get both general exclusions and policy-specific ones
        cursor.execute('''
        SELECT * FROM exclusions 
        WHERE (policy_id IS NULL OR policy_id = ?)
        ORDER BY severity DESC, pre_auth_required DESC
        ''', (policy_id,))
        
        exclusions = [dict(row) for row in cursor.fetchall()]
        
        # Filter exclusions based on description keywords
        matching_exclusions = []
        description_lower = description.lower()
        
        for exclusion in exclusions:
            if exclusion['keyword'].lower() in description_lower:
                matching_exclusions.append(exclusion)
        
        return matching_exclusions


def query_preauth_requirements(policy_id: str, claim_type: str, amount: float) -> List[Dict[str, Any]]:
    """Query pre-authorization requirements for a claim"""
    db_path = get_db_path()
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT * FROM preauth_rules 
        WHERE (policy_id IS NULL OR policy_id = ?)
        AND (claim_type = ? OR claim_type = 'any')
        AND (threshold_amount IS NULL OR ? >= threshold_amount)
        AND required = TRUE
        ORDER BY threshold_amount DESC
        ''', (policy_id, claim_type, amount))
        
        return [dict(row) for row in cursor.fetchall()]


# Initialize database when module is imported
if __name__ == "__main__":
    init_contracts_database()