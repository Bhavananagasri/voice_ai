import json
import sqlite3
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional, List

logger = logging.getLogger(__name__)

class PersistentMemory:
    def __init__(self, db_path: str = "voice_ai_memory.db"):
        """
        Initialize persistent memory with SQLite
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._initialize_database()
        
    def _initialize_database(self):
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create patients table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    phone TEXT,
                    email TEXT,
                    preferred_language TEXT DEFAULT 'en',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create appointments table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS appointments (
                    id TEXT PRIMARY KEY,
                    patient_id TEXT,
                    doctor_name TEXT,
                    date TEXT,
                    time TEXT,
                    status TEXT DEFAULT 'scheduled',
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients (id)
                )
            ''')
            
            # Create conversation_history table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    session_id TEXT,
                    user_input TEXT,
                    agent_response TEXT,
                    intent TEXT,
                    language TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients (id)
                )
            ''')
            
            # Create user_preferences table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    patient_id TEXT PRIMARY KEY,
                    preferred_doctor TEXT,
                    preferred_time_range TEXT,
                    notification_preferences TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients (id)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise
    
    async def create_patient(self, patient_id: str, name: str, phone: Optional[str] = None, email: Optional[str] = None, preferred_language: str = "en") -> bool:
        """Create a new patient record"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO patients (id, name, phone, email, preferred_language, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (patient_id, name, phone, email, preferred_language))
            
            conn.commit()
            conn.close()
            logger.info(f"Patient created: {patient_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create patient: {str(e)}")
            return False
    
    async def get_patient(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get patient information"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                columns = ['id', 'name', 'phone', 'email', 'preferred_language', 'created_at', 'updated_at']
                return dict(zip(columns, row))
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get patient: {str(e)}")
            return None
    
    async def save_appointment(self, appointment_id: str, patient_id: str, doctor_name: str, date: str, time: str, notes: Optional[str] = None) -> bool:
        """Save appointment record"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO appointments (id, patient_id, doctor_name, date, time, notes, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (appointment_id, patient_id, doctor_name, date, time, notes))
            
            conn.commit()
            conn.close()
            logger.info(f"Appointment saved: {appointment_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save appointment: {str(e)}")
            return False
    
    async def get_patient_appointments(self, patient_id: str) -> List[Dict[str, Any]]:
        """Get all appointments for a patient"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM appointments WHERE patient_id = ? ORDER BY date, time
            ''', (patient_id,))
            
            rows = cursor.fetchall()
            columns = ['id', 'patient_id', 'doctor_name', 'date', 'time', 'status', 'notes', 'created_at', 'updated_at']
            
            appointments = [dict(zip(columns, row)) for row in rows]
            
            conn.close()
            return appointments
            
        except Exception as e:
            logger.error(f"Failed to get patient appointments: {str(e)}")
            return []
    
    async def save_conversation(self, patient_id: str, session_id: str, user_input: str, agent_response: str, intent: str, language: str) -> bool:
        """Save conversation history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO conversation_history (patient_id, session_id, user_input, agent_response, intent, language)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (patient_id, session_id, user_input, agent_response, intent, language))
            
            conn.commit()
            conn.close()
            logger.info(f"Conversation saved for patient: {patient_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save conversation: {str(e)}")
            return False
    
    async def get_conversation_history(self, patient_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get conversation history for a patient"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM conversation_history WHERE patient_id = ? 
                ORDER BY timestamp DESC LIMIT ?
            ''', (patient_id, limit))
            
            rows = cursor.fetchall()
            columns = ['id', 'patient_id', 'session_id', 'user_input', 'agent_response', 'intent', 'language', 'timestamp']
            
            conversations = [dict(zip(columns, row)) for row in rows]
            
            conn.close()
            return conversations
            
        except Exception as e:
            logger.error(f"Failed to get conversation history: {str(e)}")
            return []
    
    async def update_user_preferences(self, patient_id: str, preferences: Dict[str, Any]) -> bool:
        """Update user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO user_preferences (patient_id, preferred_doctor, preferred_time_range, notification_preferences, updated_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (
                patient_id,
                preferences.get('preferred_doctor'),
                preferences.get('preferred_time_range'),
                json.dumps(preferences.get('notification_preferences', {}))
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"User preferences updated: {patient_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update user preferences: {str(e)}")
            return False
    
    async def get_user_preferences(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get user preferences"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM user_preferences WHERE patient_id = ?', (patient_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                columns = ['patient_id', 'preferred_doctor', 'preferred_time_range', 'notification_preferences', 'created_at', 'updated_at']
                prefs = dict(zip(columns, row))
                
                # Parse JSON fields
                if prefs.get('notification_preferences'):
                    prefs['notification_preferences'] = json.loads(prefs['notification_preferences'])
                
                return prefs
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get user preferences: {str(e)}")
            return None
    
    def is_healthy(self) -> bool:
        """Check if database is healthy"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            conn.close()
            return True
        except:
            return False
