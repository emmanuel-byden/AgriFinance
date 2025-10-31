from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from .db import db
from .routes.auth_routes import auth_bp
from .routes.ai_routes import ai_bp
from .routes.farmer_routes import farmer_bp
from .routes.finance_routes import finance_bp
from .routes.buyer_routes import buyer_bp
from .routes.admin_routes import admin_bp
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, resources={r"/*": {"origins": app.config.get("CORS_ALLOWED_ORIGINS", "*")}})
    JWTManager(app)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(auth_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(farmer_bp)
    app.register_blueprint(finance_bp)
    app.register_blueprint(buyer_bp)
    app.register_blueprint(admin_bp)

    @app.get('/health')
    def health():
        return {'status': 'ok'}

    @app.get('/')
    def root():
        return {
            'name': 'AgriFin Backend API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/health',
                'auth': {
                    'register': '/auth/register',
                    'login': '/auth/login'
                },
                'ai': {
                    'credit': '/ai/credit',
                    'yield': '/ai/yield',
                    'crop': '/ai/crop',
                    'anomaly': '/ai/anomaly'
                },
                'admin': {
                    'logs': '/admin/logs',
                    'fraud_alerts': '/admin/fraud-alerts'
                },
                'farmers': '/farmers/',
                'finance': '/finance/loans',
                'buyers': '/buyers/'
            }
        }

    return app
