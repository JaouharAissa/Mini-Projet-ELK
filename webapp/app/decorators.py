"""Authentication and authorization decorators."""
import functools
import logging
from flask import request, jsonify, session as flask_session
from .services.session import SessionService
from .services.security import SecurityService

log = logging.getLogger("webapp.decorators")


def login_required(f):
    """Decorator to require authentication."""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # Check for session cookie
        session_id = flask_session.get("session_id")
        if not session_id:
            return jsonify(error="Authentication required"), 401
        
        # Validate session in Redis
        session_data = SessionService.validate_session(session_id)
        if not session_data:
            flask_session.clear()
            return jsonify(error="Session expired or invalid"), 401
        
        # Attach user data to request context
        request.current_user = session_data
        
        return f(*args, **kwargs)
    return decorated_function


def role_required(*allowed_roles):
    """Decorator to require specific role(s)."""
    def decorator(f):
        @functools.wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            user_role = request.current_user.get("role")
            if user_role not in allowed_roles:
                log.warning(
                    "Access denied: user %s (role=%s) tried to access %s (requires %s)",
                    request.current_user.get("username"),
                    user_role,
                    request.path,
                    allowed_roles,
                )
                return jsonify(error="Insufficient permissions"), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def check_ip_blocked(f):
    """Decorator to check if IP is blocked."""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        ip = request.remote_addr
        if SecurityService.is_ip_blocked(ip):
            log.warning("Blocked IP %s attempted access to %s", ip, request.path)
            return jsonify(error="Access denied: IP blocked due to multiple failed login attempts"), 403
        
        return f(*args, **kwargs)
    return decorated_function
