"""
Main Flask application for Song Service microservice.
Replaces the JavaScript js-service with Python implementation.

SOLID Architecture:
- Single Responsibility: Each service handles one concern
- Open/Closed: Services extensible without modifying existing code
- Liskov Substitution: Service interfaces with consistent contracts
- Interface Segregation: Separate concerns (IVideoSource, IEnhancer, IStreamingService)
- Dependency Inversion: Routes depend on service abstractions
"""

import logging
import os
from flask import Flask, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import blueprints
from .routes import identify_bp, download_bp, search_bp, enhance_bp


def create_app():
    """
    Application factory for Flask app.
    Follows factory pattern for flexibility and testing.
    """
    app = Flask(__name__)
    
    # Configuration
    app.config['JSON_SORT_KEYS'] = False
    
    # Register blueprints (routes)
    app.register_blueprint(identify_bp)
    app.register_blueprint(download_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(enhance_bp)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint."""
        return jsonify({
            "status": "healthy",
            "service": "py-service",
            "version": "1.0.0"
        }), 200
    
    # Error handler for 404
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({
            "success": False,
            "message": "Endpoint not found"
        }), 404
    
    # Error handler for 500
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({
            "success": False,
            "message": "Internal server error"
        }), 500
    
    # Log startup
    logger.info("Flask app initialized")
    logger.info(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
    
    return app


def main():
    """Entry point for the application."""
    app = create_app()
    
    # Get configuration from environment
    port = int(os.getenv('PORT', 3000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    logger.info(f"Starting Flask server on port {port}")
    logger.info(f"Debug mode: {debug}")
    
    # Run server
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )


if __name__ == '__main__':
    main()
