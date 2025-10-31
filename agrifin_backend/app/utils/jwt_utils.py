from flask import request, jsonify
from flask_jwt_extended import decode_token
from functools import wraps
from config import Config

# Simple helpers for JWT using flask-jwt-extended token structure

def _extract_token():
    auth = request.headers.get('Authorization', '')
    if auth.startswith('Bearer '):
        return auth.split(' ', 1)[1]
    return None

def jwt_required_any(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        tok = _extract_token()
        if not tok:
            return jsonify({'msg':'missing bearer token'}), 401
        try:
            decoded = decode_token(tok, allow_expired=False, csrf_value=None, secret=Config.JWT_SECRET_KEY)
            request.user_id = decoded.get('sub')
            request.user_role = decoded.get('role')
        except Exception:
            return jsonify({'msg':'invalid token'}), 401
        return f(*args, **kwargs)
    return wrapper

def jwt_required_roles(roles):
    def deco(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            tok = _extract_token()
            if not tok:
                return jsonify({'msg':'missing bearer token'}), 401
            try:
                decoded = decode_token(tok, allow_expired=False, csrf_value=None, secret=Config.JWT_SECRET_KEY)
                role = decoded.get('role')
                request.user_id = decoded.get('sub')
                if role not in roles:
                    return jsonify({'msg':'forbidden'}), 403
            except Exception:
                return jsonify({'msg':'invalid token'}), 401
            return f(*args, **kwargs)
        return wrapper
    return deco

# Create token with manual payload
import datetime
import jwt

def create_token(user_id, role):
    payload = {
        'sub': user_id,
        'role': role,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=int(Config.JWT_ACCESS_TOKEN_EXPIRES))
    }
    return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')
