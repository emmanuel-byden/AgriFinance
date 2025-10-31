from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default="farmer")  # farmer, admin, lender, buyer
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    def set_password(self, passwd):
        self.password_hash = generate_password_hash(passwd)

    def check_password(self, passwd):
        return check_password_hash(self.password_hash, passwd)

class FarmerProfile(db.Model):
    __tablename__ = "farmer_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    farmer_code = db.Column(db.String(64), unique=True, index=True)
    name = db.Column(db.String(255))
    phone = db.Column(db.String(100))
    region = db.Column(db.String(100))
    farm_size_acres = db.Column(db.Float)
    verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PredictionLog(db.Model):
    __tablename__ = "prediction_logs"
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, nullable=True)
    input_payload = db.Column(db.JSON)
    prediction_type = db.Column(db.String(50))  # credit/yield/crop/anomaly
    prediction_result = db.Column(db.JSON)
    explanation = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FraudAlert(db.Model):
    __tablename__ = "fraud_alerts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    prediction_log_id = db.Column(db.Integer, db.ForeignKey("prediction_logs.id"), nullable=True)
    score = db.Column(db.Float)
    reason = db.Column(db.Text)
    resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
