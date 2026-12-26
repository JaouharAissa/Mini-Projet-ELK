import logging
from flask import Flask, jsonify
from .config import Config
from .services.clients import init_clients, startup_check
from .services.auth import AuthService

def create_app():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    # Configurer le dossier static à la racine du projet
    app = Flask(__name__, static_folder="../static", template_folder="templates")
    app.config.from_object(Config)
    init_clients(app)
    
    from .routes.api import bp as api_bp
    from .routes.health import bp as health_bp
    from .routes.upload import bp as upload_bp
    from .routes.docs import bp as docs_bp, swaggerui_blueprint
    from .routes.auth import bp as auth_bp
    from .routes.web import bp as web_bp
    from .routes.alerts import alerts_bp
    from .routes.metadata import bp as metadata_bp
    from .routes.ml_anomalies import bp as ml_bp
    
    for bp in (web_bp, health_bp, upload_bp, api_bp, docs_bp, auth_bp, alerts_bp, metadata_bp, ml_bp):
        app.register_blueprint(bp)
    
    # Enregistrer Swagger UI
    app.register_blueprint(swaggerui_blueprint)
    
    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error=f"File too large (max {app.config['MAX_UPLOAD_MB']} MB)."), 413
    
    @app.errorhandler(404)
    def not_found(error):
        """404 error handler."""
        from flask import render_template, request
        # Return JSON for API requests, HTML for web requests
        if request.path.startswith('/api/'):
            return jsonify(error="Endpoint not found"), 404
        return render_template("404.html"), 404
    
    startup_check(app)
    
    # Initialize default users (admin, analyste)
    with app.app_context():
        AuthService.initialize_default_users()
    
    return app
