"""Data models for authentication and business logic."""
from datetime import datetime, timezone
from typing import Optional
from werkzeug.security import generate_password_hash, check_password_hash


class User:
    """User model with authentication and role management."""
    
    ROLES = {"admin", "analyste", "viewer"}
    
    def __init__(
        self,
        username: str,
        email: str,
        role: str = "viewer",
        password_hash: Optional[str] = None,
        created_at: Optional[datetime] = None,
        last_login: Optional[datetime] = None,
        is_active: bool = True,
        _id: Optional[str] = None,
    ):
        self.username = username
        self.email = email
        self.role = role if role in self.ROLES else "viewer"
        self.password_hash = password_hash
        self.created_at = created_at or datetime.now(timezone.utc)
        self.last_login = last_login
        self.is_active = is_active
        self._id = _id
    
    def set_password(self, password: str):
        """Hash and store password using Werkzeug."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Verify password against stored hash."""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self, include_password_hash: bool = False) -> dict:
        """Convert to dictionary for MongoDB storage."""
        data = {
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at,
            "last_login": self.last_login,
            "is_active": self.is_active,
        }
        if include_password_hash:
            data["password_hash"] = self.password_hash
        if self._id:
            data["_id"] = self._id
        return data
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create User instance from MongoDB document."""
        return cls(
            username=data.get("username", ""),
            email=data.get("email", ""),
            role=data.get("role", "viewer"),
            password_hash=data.get("password_hash"),
            created_at=data.get("created_at"),
            last_login=data.get("last_login"),
            is_active=data.get("is_active", True),
            _id=str(data["_id"]) if "_id" in data else None,
        )
    
    def has_role(self, *roles: str) -> bool:
        """Check if user has one of the specified roles."""
        return self.role in roles
    
    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
