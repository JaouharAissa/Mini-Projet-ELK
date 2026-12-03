"""Authentication service for user management."""
import logging
from datetime import datetime, timezone
from typing import Optional
from flask import current_app
from ..models import User

log = logging.getLogger("webapp.auth")


class AuthService:
    """Handle user authentication, registration, and session management."""
    
    @staticmethod
    def get_users_collection():
        """Get MongoDB users collection."""
        db = current_app.extensions["db"]
        return db.users
    
    @staticmethod
    def create_user(username: str, email: str, password: str, role: str = "viewer") -> Optional[User]:
        """Create a new user with hashed password."""
        collection = AuthService.get_users_collection()
        
        # Check if user already exists
        if collection.find_one({"username": username}):
            log.warning("User creation failed: username '%s' already exists", username)
            return None
        
        if collection.find_one({"email": email}):
            log.warning("User creation failed: email '%s' already exists", email)
            return None
        
        # Create user
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        
        # Insert into MongoDB
        result = collection.insert_one(user.to_dict(include_password_hash=True))
        user._id = str(result.inserted_id)
        
        log.info("User created: %s (role=%s)", username, role)
        return user
    
    @staticmethod
    def authenticate(username: str, password: str) -> Optional[User]:
        """Authenticate user by username and password."""
        collection = AuthService.get_users_collection()
        
        user_doc = collection.find_one({"username": username})
        if not user_doc:
            log.warning("Authentication failed: user '%s' not found", username)
            return None
        
        user = User.from_dict(user_doc)
        
        if not user.is_active:
            log.warning("Authentication failed: user '%s' is inactive", username)
            return None
        
        if not user.check_password(password):
            log.warning("Authentication failed: invalid password for user '%s'", username)
            return None
        
        # Update last login
        collection.update_one(
            {"_id": user_doc["_id"]},
            {"$set": {"last_login": datetime.now(timezone.utc)}}
        )
        
        log.info("User authenticated: %s", username)
        return user
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[User]:
        """Retrieve user by username."""
        collection = AuthService.get_users_collection()
        user_doc = collection.find_one({"username": username})
        return User.from_dict(user_doc) if user_doc else None
    
    @staticmethod
    def get_user_by_id(user_id: str) -> Optional[User]:
        """Retrieve user by MongoDB ObjectId."""
        from bson import ObjectId
        collection = AuthService.get_users_collection()
        try:
            user_doc = collection.find_one({"_id": ObjectId(user_id)})
            return User.from_dict(user_doc) if user_doc else None
        except Exception as e:
            log.error("Failed to get user by id %s: %s", user_id, e)
            return None
    
    @staticmethod
    def update_user(username: str, **updates) -> bool:
        """Update user fields."""
        collection = AuthService.get_users_collection()
        result = collection.update_one({"username": username}, {"$set": updates})
        return result.modified_count > 0
    
    @staticmethod
    def initialize_default_users():
        """Create default admin and analyste users if they don't exist."""
        collection = AuthService.get_users_collection()
        
        # Create unique indexes (ignore error if already exists)
        try:
            collection.create_index("username", unique=True)
        except Exception:
            pass
        try:
            collection.create_index("email", unique=True)
        except Exception:
            pass
        
        default_users = [
            {
                "username": "admin",
                "email": "admin@logmonitor.local",
                "password": "Admin@2024",
                "role": "admin",
            },
            {
                "username": "analyste",
                "email": "analyste@logmonitor.local",
                "password": "Analyste@2024",
                "role": "analyste",
            },
        ]
        
        for user_data in default_users:
            try:
                existing = collection.find_one({"username": user_data["username"]})
                if not existing:
                    user = User(
                        username=user_data["username"],
                        email=user_data["email"],
                        role=user_data["role"],
                    )
                    user.set_password(user_data["password"])
                    collection.insert_one(user.to_dict(include_password_hash=True))
                    log.info("Default user created: %s (%s)", user_data["username"], user_data["role"])
                else:
                    log.info("Default user already exists: %s", user_data["username"])
            except Exception as e:
                # Ignore duplicate key errors
                log.warning("Could not create user %s: %s", user_data["username"], e)
