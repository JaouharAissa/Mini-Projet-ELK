"""Authentication routes: login, logout, session management."""
import logging
from flask import Blueprint, request, jsonify, session as flask_session
from ..services.auth import AuthService
from ..services.session import SessionService
from ..services.security import SecurityService
from ..decorators import login_required, check_ip_blocked

bp = Blueprint("auth", __name__, url_prefix="/api/v1/auth")
log = logging.getLogger("webapp.routes.auth")


@bp.route("/login", methods=["POST"])
@check_ip_blocked
def login():
    """
    Login endpoint.
    
    Request body:
        {
            "username": "admin",
            "password": "Admin@2024"
        }
    
    Returns:
        200: {"message": "Login successful", "user": {...}}
        400: {"error": "Missing username or password"}
        401: {"error": "Invalid credentials"}
        403: {"error": "IP blocked"}
    """
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    
    if not username or not password:
        return jsonify(error="Missing username or password"), 400
    
    ip = request.remote_addr
    
    # Authenticate user
    user = AuthService.authenticate(username, password)
    if not user:
        # Record failed login
        blocked = SecurityService.record_failed_login(ip)
        if blocked:
            return jsonify(error="Too many failed attempts. IP blocked for 15 minutes."), 403
        
        return jsonify(error="Invalid credentials"), 401
    
    # Reset failed login counter
    SecurityService.reset_failed_logins(ip)
    
    # Create session
    session_id = SessionService.create_session(
        user_id=user._id,
        username=user.username,
        role=user.role,
        ip=ip
    )
    
    # Store session ID in Flask session cookie
    flask_session["session_id"] = session_id
    flask_session.permanent = True
    
    return jsonify(
        message="Login successful",
        user={
            "username": user.username,
            "email": user.email,
            "role": user.role,
        }
    ), 200


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """
    Logout endpoint (requires authentication).
    
    Returns:
        200: {"message": "Logout successful"}
        401: {"error": "Authentication required"}
    """
    session_id = flask_session.get("session_id")
    if session_id:
        SessionService.delete_session(session_id)
    
    flask_session.clear()
    
    return jsonify(message="Logout successful"), 200


@bp.route("/me", methods=["GET"])
@login_required
def get_current_user():
    """
    Get current authenticated user.
    
    Returns:
        200: {"user": {...}}
        401: {"error": "Authentication required"}
    """
    return jsonify(user=request.current_user), 200


@bp.route("/status", methods=["GET"])
def auth_status():
    """
    Check authentication status.
    
    Returns:
        200: {"authenticated": true/false, "user": {...} or null}
    """
    session_id = flask_session.get("session_id")
    if not session_id:
        return jsonify(authenticated=False, user=None), 200
    
    session_data = SessionService.validate_session(session_id)
    if not session_data:
        flask_session.clear()
        return jsonify(authenticated=False, user=None), 200
    
    return jsonify(authenticated=True, user=session_data), 200
