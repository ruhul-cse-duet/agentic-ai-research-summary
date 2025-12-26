"""
Agentic AI Research Summary Application
Flask application for multi-agent research pipeline with Ollama
"""
from flask import Flask, jsonify
from routes.research_routes import research_bp
from config.settings import FLASK_DEBUG, FLASK_HOST, FLASK_PORT
from utils.logger import setup_logger
import sys

logger = setup_logger(__name__)

def create_app():
    """
    Application factory function with error handling.
    
    Returns:
        Flask: Configured Flask application
        
    Raises:
        RuntimeError: If application creation fails
    """
    try:
        app = Flask(__name__, static_folder="static", template_folder="templates")
        
        # Configuration with fallbacks
        app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
        app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max request size
        app.config['JSON_SORT_KEYS'] = False
        
        # Error handlers
        @app.errorhandler(404)
        def not_found(error):
            logger.warning(f"404 error: {error}")
            return jsonify({"error": "Resource not found"}), 404
        
        @app.errorhandler(500)
        def internal_error(error):
            logger.error(f"500 error: {error}", exc_info=True)
            return jsonify({"error": "Internal server error"}), 500
        
        @app.errorhandler(413)
        def request_too_large(error):
            logger.warning(f"413 error: {error}")
            return jsonify({"error": "Request too large"}), 413
        
        @app.errorhandler(Exception)
        def handle_exception(error):
            logger.error(f"Unhandled exception: {error}", exc_info=True)
            return jsonify({"error": "An unexpected error occurred"}), 500
        
        # Register blueprints
        try:
            app.register_blueprint(research_bp)
            logger.info("Research blueprint registered successfully")
        except Exception as e:
            logger.error(f"Failed to register blueprint: {e}")
            raise RuntimeError(f"Blueprint registration failed: {e}")
        
        logger.info("Flask application created successfully")
        return app
        
    except Exception as e:
        logger.critical(f"Failed to create Flask application: {e}", exc_info=True)
        raise RuntimeError(f"Application creation failed: {e}")


if __name__ == "__main__":
    try:
        # Validate critical services before starting
        logger.info("Validating services...")
        
        from services.llm_service import ollama_service
        from services.embedding_service import vector_store
        
        if ollama_service is None:
            logger.error("Ollama service failed to initialize")
            sys.exit(1)
        
        if vector_store is None:
            logger.error("Vector store failed to initialize")
            sys.exit(1)
        
        if not ollama_service.check_connection():
            logger.error("Cannot connect to Ollama. Please ensure Ollama is running.")
            sys.exit(1)
        
        logger.info("All services validated successfully")
        
        # Create and run application
        app = create_app()
        logger.info(f"Starting Flask server on {FLASK_HOST}:{FLASK_PORT}")
        logger.info(f"Debug mode: {FLASK_DEBUG}")
        
        app.run(
            host=FLASK_HOST,
            port=FLASK_PORT,
            debug=FLASK_DEBUG,
            threaded=True
        )
        
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Application startup failed: {e}", exc_info=True)
        sys.exit(1)
