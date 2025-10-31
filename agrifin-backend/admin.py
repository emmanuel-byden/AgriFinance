from flask import Blueprint, jsonify, request
from models import PredictionLog, FraudAlert, db
from flask_jwt_extended import jwt_required, get_jwt

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

def is_admin_claims():
    claims = get_jwt()
    return claims.get("role") in ("admin", "superadmin")

@admin_bp.route("/logs", methods=["GET"])
@jwt_required()
def get_logs():
    if not is_admin_claims():
        return jsonify({"msg":"forbidden"}), 403
    page = int(request.args.get("page", 1))
    per = int(request.args.get("per", 50))
    q = PredictionLog.query.order_by(PredictionLog.created_at.desc()).paginate(page=page, per_page=per, error_out=False)
    items = []
    for r in q.items:
        items.append({
            "id": r.id,
            "farmer_id": r.farmer_id,
            "type": r.prediction_type,
            "result": r.prediction_result,
            "explanation": r.explanation,
            "created_at": r.created_at.isoformat()
        })
    return jsonify({"items": items, "total": q.total})

@admin_bp.route("/fraud-alerts", methods=["GET"])
@jwt_required()
def get_alerts():
    if not is_admin_claims():
        return jsonify({"msg":"forbidden"}), 403
    alerts = FraudAlert.query.order_by(FraudAlert.created_at.desc()).limit(200).all()
    res = [{"id":a.id,"user_id":a.user_id,"score":a.score,"reason":a.reason,"resolved":a.resolved,"created_at":a.created_at.isoformat()} for a in alerts]
    return jsonify(res)
