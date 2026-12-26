"""Web UI routes for frontend pages."""
import logging
from flask import Blueprint, render_template, redirect, url_for, session as flask_session

bp = Blueprint("web", __name__)
log = logging.getLogger("webapp.routes.web")


@bp.route("/")
def index():
    """Redirect to dashboard if logged in, otherwise to login page."""
    if flask_session.get("session_id"):
        return redirect(url_for("web.dashboard"))
    return redirect(url_for("web.login_page"))


@bp.route("/login")
def login_page():
    """Login page."""
    return render_template("login.html")


@bp.route("/dashboard")
def dashboard():
    """Dashboard page with KPIs and charts."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("dashboard.html")


@bp.route("/upload-ui")
def upload_page():
    """Upload page with drag & drop."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("upload.html")


@bp.route("/search-ui")
def search_page():
    """Search page with filters."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("search.html")


@bp.route("/results")
def results_page():
    """Results page with DataTables."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("results.html")


@bp.route("/kibana-ui")
def kibana_page():
    """Kibana iframe page."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("kibana.html")


@bp.route("/metadata-ui")
def metadata_page():
    """Metadata streaming page."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("metadata.html")


@bp.route("/ml-anomalies")
def ml_anomalies_page():
    """ML Anomaly Detection page."""
    if not flask_session.get("session_id"):
        return redirect(url_for("web.login_page"))
    return render_template("ml_anomalies.html")


@bp.errorhandler(404)
def not_found(error):
    """404 error handler."""
    return render_template("404.html"), 404
