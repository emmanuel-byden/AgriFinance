from flask import Flask
from config import Config
from models import db, User
from auth import auth_bp
from predict import bp as predict_bp
from admin import admin_bp
from utils import init_cors, init_limiter, setup_logging
from flask_jwt_extended import JWTManager
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    setup_logging()
    db.init_app(app)
    JWTManager(app)
    init_cors(app)
    init_limiter(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(admin_bp)
    return app

app = create_app()

# Bootstrap DB & admin user
with app.app_context():
    db.create_all()
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if admin_email and admin_password:
        if not User.query.filter_by(email=admin_email).first():
            u = User(email=admin_email, role="admin")
            u.set_password(admin_password)
            db.session.add(u)
            db.session.commit()
            app.logger.info("Created initial admin user")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
