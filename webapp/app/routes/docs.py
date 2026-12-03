"""Documentation API (Swagger UI et fichier OpenAPI)."""
from flask import Blueprint, send_from_directory, current_app
from flask_swagger_ui import get_swaggerui_blueprint

bp = Blueprint("docs", __name__)

# Configuration de Swagger UI
SWAGGER_URL = "/api/docs"
API_URL = "/api/openapi.yaml"

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        "app_name": "Mini-Projet-ELK API",
        "docExpansion": "list",
        "defaultModelsExpandDepth": 2,
    }
)

@bp.route("/api/openapi.yaml")
def openapi_spec():
    """Servir le fichier OpenAPI depuis static/."""
    return send_from_directory(
        current_app.static_folder,
        "openapi.yaml",
        mimetype="text/yaml"
    )
