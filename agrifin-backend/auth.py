from flask import Blueprint, request, jsonify
from models import db, User
from flask_jwt_extended import create_access_token

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "farmer")
    if not email or not password:
        return jsonify({"msg":"email and password required"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"msg":"user exists"}), 400
    u = User(email=email, role=role)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return jsonify({"msg":"registered"}), 201

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    u = User.query.filter_by(email=email).first()
    if not u or not u.check_password(password):
        return jsonify({"msg":"bad credentials"}), 401
    additional_claims = {"role": u.role}
    access_token = create_access_token(identity=u.id, additional_claims=additional_claims)
    return jsonify({"access_token": access_token, "role": u.role})
