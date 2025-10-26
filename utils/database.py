"""
Database manager for storing user sessions
"""

import sqlite3
import json
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from config import DB_FILE

logger = logging.getLogger(__name__)


class Database:
    """SQLite database for user sessions"""
    
    def __init__(self):
        self.db_file = DB_FILE
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_sessions (
                    telegram_id INTEGER PRIMARY KEY,
                    access_token TEXT,
                    refresh_token TEXT,
                    email TEXT,
                    username TEXT,
                    selected_group_id INTEGER,
                    last_activity TIMESTAMP,
                    user_data TEXT
                )
            ''')
            conn.commit()
    
    def save_session(self, telegram_id: int, access_token: str, 
                     refresh_token: str, email: str, username: str):
        """Save user session"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO user_sessions 
                (telegram_id, access_token, refresh_token, email, username, last_activity)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (telegram_id, access_token, refresh_token, email, username, datetime.now()))
            conn.commit()
    
    def get_session(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """Get user session"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT access_token, refresh_token, email, username, 
                       selected_group_id, user_data
                FROM user_sessions WHERE telegram_id = ?
            ''', (telegram_id,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'access_token': row[0],
                    'refresh_token': row[1],
                    'email': row[2],
                    'username': row[3],
                    'selected_group_id': row[4],
                    'user_data': json.loads(row[5]) if row[5] else {}
                }
            return None
    
    def update_tokens(self, telegram_id: int, access_token: str, refresh_token: str):
        """Update user tokens"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_sessions 
                SET access_token = ?, refresh_token = ?, last_activity = ?
                WHERE telegram_id = ?
            ''', (access_token, refresh_token, datetime.now(), telegram_id))
            conn.commit()
    
    def set_selected_group(self, telegram_id: int, group_id: int):
        """Set user's selected group"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_sessions 
                SET selected_group_id = ?, last_activity = ?
                WHERE telegram_id = ?
            ''', (group_id, datetime.now(), telegram_id))
            conn.commit()
    
    def save_user_data(self, telegram_id: int, data: Dict[str, Any]):
        """Save additional user data"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE user_sessions 
                SET user_data = ?, last_activity = ?
                WHERE telegram_id = ?
            ''', (json.dumps(data), datetime.now(), telegram_id))
            conn.commit()
    
    def delete_session(self, telegram_id: int):
        """Delete user session (logout)"""
        with sqlite3.connect(self.db_file) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM user_sessions WHERE telegram_id = ?', (telegram_id,))
            conn.commit()
    
    def is_authenticated(self, telegram_id: int) -> bool:
        """Check if user is authenticated"""
        session = self.get_session(telegram_id)
        return session is not None and session.get('access_token') is not None


# Global database instance
db = Database()
