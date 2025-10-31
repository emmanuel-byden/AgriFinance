from flask import Blueprint, jsonify, request
from ..models import AILog, FraudAlert, db
from ..utils.jwt_utils import jwt_required_roles

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/logs', methods=['GET'])
@jwt_required_roles(['admin'])
def get_logs():
    rows = AILog.query.order_by(AILog.created_at.desc()).limit(200).all()
    items = [{
        'id': r.id,
        'user_id': r.user_id,
        'payload': r.payload,
        'result': r.result,
        'explanation': r.explanation,
        'created_at': r.created_at.isoformat()
    } for r in rows]
    return jsonify({'items': items})

@admin_bp.route('/fraud-alerts', methods=['GET'])
@jwt_required_roles(['admin'])
def get_fraud_alerts():
    rows = FraudAlert.query.order_by(FraudAlert.created_at.desc()).limit(200).all()
    items = [{
        'id': r.id,
        'user_id': r.user_id,
        'score': r.score,
        'reason': r.reason,
        'resolved': r.resolved,
        'created_at': r.created_at.isoformat()
    } for r in rows]
    return jsonify({'items': items})
