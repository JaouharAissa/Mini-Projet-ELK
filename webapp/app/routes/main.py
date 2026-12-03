from flask import Blueprint, redirect, url_for, session as flask_session

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    """Redirect to dashboard if logged in, otherwise to login page."""
    if flask_session.get("session_id"):
        return redirect(url_for("web.dashboard"))
    return redirect(url_for("web.login_page"))
