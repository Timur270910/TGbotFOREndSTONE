import sqlite3
from datetime import datetime
from typing import Optional, List, Tuple

DB_PATH = "donations.db"

def init_database():
    """Initialize SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create donations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            mc_nick TEXT NOT NULL,
            item TEXT NOT NULL,
            price INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create total_revenue table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS total_revenue (
            id INTEGER PRIMARY KEY,
            total INTEGER DEFAULT 0
        )
    ''')
    
    # Initialize revenue record if not exists
    cursor.execute('INSERT OR IGNORE INTO total_revenue (id, total) VALUES (1, 0)')
    
    conn.commit()
    conn.close()

def add_donation(user_id: int, mc_nick: str, item: str, price: int) -> int:
    """Add a new donation record. Returns donation ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO donations (user_id, mc_nick, item, price, status, created_at)
        VALUES (?, ?, ?, ?, 'pending', ?)
    ''', (user_id, mc_nick, item, price, datetime.now()))
    
    donation_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return donation_id

def update_donation_status(donation_id: int, status: str):
    """Update donation status (pending, completed, cancelled)."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE donations SET status = ? WHERE id = ?
    ''', (status, donation_id))
    
    # If completed, update total revenue
    if status == 'completed':
        cursor.execute('SELECT price FROM donations WHERE id = ?', (donation_id,))
        result = cursor.fetchone()
        if result:
            price = result[0]
            cursor.execute('UPDATE total_revenue SET total = total + ? WHERE id = 1', (price,))
    
    conn.commit()
    conn.close()

def get_total_revenue() -> int:
    """Get total revenue from all completed donations."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT total FROM total_revenue WHERE id = 1')
    result = cursor.fetchone()
    
    conn.close()
    
    return result[0] if result else 0

def get_donation_stats() -> dict:
    """Get donation statistics."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    stats = {}
    
    # Total donations
    cursor.execute('SELECT COUNT(*) FROM donations')
    stats['total'] = cursor.fetchone()[0]
    
    # Pending donations
    cursor.execute("SELECT COUNT(*) FROM donations WHERE status = 'pending'")
    stats['pending'] = cursor.fetchone()[0]
    
    # Completed donations
    cursor.execute("SELECT COUNT(*) FROM donations WHERE status = 'completed'")
    stats['completed'] = cursor.fetchone()[0]
    
    # Cancelled donations
    cursor.execute("SELECT COUNT(*) FROM donations WHERE status = 'cancelled'")
    stats['cancelled'] = cursor.fetchone()[0]
    
    conn.close()
    
    return stats

def get_pending_donations() -> List[Tuple]:
    """Get all pending donations."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, user_id, mc_nick, item, price, created_at 
        FROM donations 
        WHERE status = 'pending'
        ORDER BY created_at DESC
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    return results

def get_donation_by_id(donation_id: int) -> Optional[Tuple]:
    """Get donation by ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, user_id, mc_nick, item, price, status, created_at 
        FROM donations 
        WHERE id = ?
    ''', (donation_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return result
