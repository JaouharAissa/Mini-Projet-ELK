"""Session management with Redis."""
import logging
import secrets
from datetime import datetime, timezone
from typing import Optional
from flask import current_app

log = logging.getLogger("webapp.session")

SESSION_TTL_SECONDS = 1800  # 30 minutes


class SessionService:
    """Manage user sessions in Redis."""
    
    @staticmethod
    def create_session(user_id: str, username: str, role: str, ip: str) -> str:
        """Create a new session in Redis and return session ID."""
        redis_client = current_app.extensions["redis"]
        
        session_id = secrets.token_urlsafe(32)
        session_key = f"session:{session_id}"
        
        session_data = {
            "user_id": user_id,
            "username": username,
            "role": role,
            "ip": ip,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "last_activity": datetime.now(timezone.utc).isoformat(),
        }
        
        # Store session in Redis with TTL
        redis_client.hset(session_key, mapping=session_data)
        redis_client.expire(session_key, SESSION_TTL_SECONDS)
        
        log.info("Session created for user %s (session_id=%s, ip=%s)", username, session_id[:8], ip)
        return session_id
    
    @staticmethod
    def get_session(session_id: str) -> Optional[dict]:
        """Retrieve session data from Redis."""
        redis_client = current_app.extensions["redis"]
        session_key = f"session:{session_id}"
        
        session_data = redis_client.hgetall(session_key)
        if not session_data:
            return None
        
        # Refresh TTL on access
        redis_client.expire(session_key, SESSION_TTL_SECONDS)
        
        # Update last activity
        redis_client.hset(
            session_key,
            "last_activity",
            datetime.now(timezone.utc).isoformat()
        )
        
        return session_data
    
    @staticmethod
    def delete_session(session_id: str):
        """Delete session from Redis (logout)."""
        redis_client = current_app.extensions["redis"]
        session_key = f"session:{session_id}"
        
        session_data = redis_client.hgetall(session_key)
        redis_client.delete(session_key)
        
        if session_data:
            log.info("Session deleted for user %s (session_id=%s)", 
                    session_data.get("username", "unknown"), session_id[:8])
    
    @staticmethod
    def validate_session(session_id: str) -> Optional[dict]:
        """Validate session and return user data if valid."""
        return SessionService.get_session(session_id)
