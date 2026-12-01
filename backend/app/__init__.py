"""
Flask application factory
"""
import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_mail import Mail

from config.database import init_db
from config.settings import config


# Initialize extensions
jwt = JWTManager()
mail = Mail()


def create_app(config_name=None):
    """Create and configure Flask application"""

    # Create Flask app
    # Set static and template folders to serve frontend
    app = Flask(__name__,
                static_folder='../../frontend',
                static_url_path='/frontend')

    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app.config.from_object(config[config_name])

    # Initialize extensions
    init_db(app)
    jwt.init_app(app)
    mail.init_app(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])

    # Register blueprints (routes)
    from app.routes import auth, manager, resident, announcement, complaint, payment, expense
    app.register_blueprint(auth.bp)
    app.register_blueprint(manager.bp)
    app.register_blueprint(resident.bp)
    app.register_blueprint(announcement.bp)
    app.register_blueprint(complaint.bp)
    app.register_blueprint(payment.bp)
    app.register_blueprint(expense.bp)

    # Create upload folder if it doesn't exist
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    # Create logs folder if it doesn't exist
    os.makedirs('logs', exist_ok=True)

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'message': 'Apartman Yonetim Sistemi API is running'}, 200

    # Serve frontend pages
    @app.route('/')
    def index():
        return send_from_directory(app.static_folder, 'login.html')

    @app.route('/manager')
    def manager_index():
        return send_from_directory(app.static_folder, 'login.html')

    @app.route('/resident')
    def resident_index():
        return send_from_directory(app.static_folder, 'login.html')

    return app
