from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from models import db
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    CORS(app)
    db.init_app(app)
    jwt = JWTManager(app)

    # Register Blueprints
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.resident_routes import resident_bp
    from routes.ai_routes import ai_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(resident_bp, url_prefix='/api/resident')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')

    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({"status": "healthy"}), 200

    # In actual deployment we might not want to create tables here, 
    # but for this dev setup we can create them on first request.
    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            print("Could not create database tables (maybe DB not reachable yet?):", e)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5001, debug=True)
