from flask import Blueprint, request, jsonify
from ..models import db, User
from ..utils.jwt_utils import create_token

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json or {}
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', 'farmer')
    if not email or not password:
        return jsonify({'msg':'email and password required'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'msg':'user exists'}), 400
    u = User(email=email, role=role)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return jsonify({'msg':'registered'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json or {}
    email = data.get('email')
    password = data.get('password')
    u = User.query.filter_by(email=email).first()
    if not u or not u.check_password(password):
        return jsonify({'msg':'bad credentials'}), 401
    token = create_token(u.id, u.role)
    return jsonify({'access_token': token, 'role': u.role})
