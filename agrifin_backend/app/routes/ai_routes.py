from flask import Blueprint, request, jsonify
from ..utils.jwt_utils import jwt_required_any
from ..utils.ai_model import predict_credit, predict_yield, predict_crop, predict_anomaly
from ..models import db, AILog, FraudAlert

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')

@ai_bp.route('/credit', methods=['POST'])
@jwt_required_any
def ai_credit():
    user_id = getattr(request, 'user_id', None)
    payload = request.json or {}
    result, explanation = predict_credit(payload)
    db.session.add(AILog(user_id=user_id, payload=payload, result=result, explanation=explanation))
    db.session.commit()
    if result.get('probability', 1.0) < 0.25:
        db.session.add(FraudAlert(user_id=user_id, score=1.0, reason='Very low credit probability'))
        db.session.commit()
    return jsonify({'prediction': result, 'explanation': explanation})

@ai_bp.route('/yield', methods=['POST'])
@jwt_required_any
def ai_yield():
    user_id = getattr(request, 'user_id', None)
    payload = request.json or {}
    result = predict_yield(payload)
    db.session.add(AILog(user_id=user_id, payload=payload, result=result, explanation=None))
    db.session.commit()
    return jsonify(result)

@ai_bp.route('/crop', methods=['POST'])
@jwt_required_any
def ai_crop():
    user_id = getattr(request, 'user_id', None)
    payload = request.json or {}
    result = predict_crop(payload)
    db.session.add(AILog(user_id=user_id, payload=payload, result=result, explanation=None))
    db.session.commit()
    return jsonify(result)

@ai_bp.route('/anomaly', methods=['POST'])
@jwt_required_any
def ai_anomaly():
    user_id = getattr(request, 'user_id', None)
    payload = request.json or {}
    result = predict_anomaly(payload)
    db.session.add(AILog(user_id=user_id, payload=payload, result=result, explanation=None))
    db.session.commit()
    return jsonify(result)
