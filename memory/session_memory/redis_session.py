import json
import logging
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class RedisSessionMemory:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, password: Optional[str] = None):
        """
        Initialize Redis session memory with fallback
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password
        """
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.redis_client = None
        self.fallback_memory = {}  # In-memory fallback
        self.redis_available = False
        self.session_ttl = 3600  # 1 hour TTL
        
    def _get_client(self):
        """Get Redis client with fallback"""
        try:
            if self.redis_client is None:
                import redis
                self.redis_client = redis.Redis(
                    host=self.host,
                    port=self.port,
                    db=self.db,
                    password=self.password,
                    decode_responses=True
                )
                self.redis_client.ping()
                self.redis_available = True
                logger.info("Redis connection established")
            return self.redis_client
        except Exception as e:
            logger.warning(f"Redis not available, using in-memory fallback: {str(e)}")
            self.redis_available = False
            self.redis_client = None
            return None
    
    async def create_session(self, session_id: str, initial_context: Optional[Dict[str, Any]] = None) -> bool:
        """Create a new session"""
        try:
            default_context = {
                "session_id": session_id,
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "language": "en",
                "conversation_history": [],
                "current_intent": None,
                "pending_parameters": {},
                "user_preferences": {}
            }
            
            if initial_context:
                default_context.update(initial_context)
            
            if self.redis_available:
                client = self._get_client()
                if client:
                    session_key = f"session:{session_id}"
                    await asyncio.get_event_loop().run_in_executor(
                        None,
                        lambda: client.setex(
                            session_key,
                            self.session_ttl,
                            json.dumps(default_context)
                        )
                    )
                    logger.info(f"Session created in Redis: {session_id}")
                    return True
            
            # Fallback to in-memory
            self.fallback_memory[session_id] = default_context
            logger.info(f"Session created in memory: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create session {session_id}: {str(e)}")
            return False
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session context"""
        try:
            if self.redis_available:
                client = self._get_client()
                if client:
                    session_key = f"session:{session_id}"
                    session_data = await asyncio.get_event_loop().run_in_executor(
                        None,
                        lambda: client.get(session_key)
                    )
                    if session_data:
                        context = json.loads(session_data)
                        logger.info(f"Session retrieved from Redis: {session_id}")
                        return context
            
            # Fallback to in-memory
            if session_id in self.fallback_memory:
                context = self.fallback_memory[session_id]
                logger.info(f"Session retrieved from memory: {session_id}")
                return context
            
            logger.warning(f"Session not found: {session_id}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {str(e)}")
            return None
    
    async def update_session(self, session_id: str, context: Dict[str, Any]) -> bool:
        """Update session context"""
        try:
            existing_context = await self.get_session(session_id)
            if not existing_context:
                return await self.create_session(session_id, context)
            
            existing_context.update(context)
            existing_context["last_updated"] = datetime.now().isoformat()
            
            if self.redis_available:
                client = self._get_client()
                if client:
                    session_key = f"session:{session_id}"
                    await asyncio.get_event_loop().run_in_executor(
                        None,
                        lambda: client.setex(
                            session_key,
                            self.session_ttl,
                            json.dumps(existing_context)
                        )
                    )
                    logger.info(f"Session updated in Redis: {session_id}")
                    return True
            
            # Fallback to in-memory
            self.fallback_memory[session_id] = existing_context
            logger.info(f"Session updated in memory: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update session {session_id}: {str(e)}")
            return False
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        try:
            if self.redis_available:
                client = self._get_client()
                if client:
                    session_key = f"session:{session_id}"
                    await asyncio.get_event_loop().run_in_executor(
                        None,
                        lambda: client.delete(session_key)
                    )
                    logger.info(f"Session deleted from Redis: {session_id}")
            
            # Fallback to in-memory
            if session_id in self.fallback_memory:
                del self.fallback_memory[session_id]
                logger.info(f"Session deleted from memory: {session_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {str(e)}")
            return False
    
    async def add_conversation_turn(self, session_id: str, user_input: str, agent_response: str, intent: Optional[str] = None) -> bool:
        """Add conversation turn to session history"""
        try:
            context = await self.get_session(session_id)
            if not context:
                await self.create_session(session_id)
                context = await self.get_session(session_id)
            
            conversation_turn = {
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "agent_response": agent_response,
                "intent": intent
            }
            
            context["conversation_history"].append(conversation_turn)
            
            # Keep only last 10 turns
            if len(context["conversation_history"]) > 10:
                context["conversation_history"] = context["conversation_history"][-10:]
            
            return await self.update_session(session_id, context)
            
        except Exception as e:
            logger.error(f"Failed to add conversation turn: {str(e)}")
            return False
    
    def is_healthy(self) -> bool:
        """Check if Redis session memory is healthy"""
        try:
            if self.redis_available and self.redis_client:
                client = self._get_client()
                if client:
                    client.ping()
                    return True
            # Fallback is always healthy
            return True
        except:
            # Fallback is always healthy
            return True
