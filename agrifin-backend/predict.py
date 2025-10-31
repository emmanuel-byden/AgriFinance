from flask import Blueprint, request, jsonify, current_app
import os, joblib, json, numpy as np, pandas as pd
from models import db, PredictionLog, FraudAlert
import shap
from flask_jwt_extended import jwt_required, get_jwt

bp = Blueprint("predict", __name__, url_prefix="/predict")

MODEL_DIR = os.getenv("MODEL_DIR", "./models/agrifin_ai_assister")
preprocessor = joblib.load(os.path.join(MODEL_DIR, "preprocessor.joblib"))
credit_model = joblib.load(os.path.join(MODEL_DIR, "agrifin_credit_model.pkl"))
yield_model = joblib.load(os.path.join(MODEL_DIR, "agrifin_yield_model.pkl"))
crop_model = joblib.load(os.path.join(MODEL_DIR, "agrifin_crop_model.pkl"))
anomaly_model = joblib.load(os.path.join(MODEL_DIR, "agrifin_anomaly_model.joblib"))

with open(os.path.join(MODEL_DIR, "feature_names.json"), "r") as f:
    FEATURE_NAMES = json.load(f)

try:
    shap_explainer = shap.TreeExplainer(credit_model)
except Exception:
    shap_explainer = None

def save_prediction_log(user_id, payload, ptype, result, explanation=None):
    pl = PredictionLog(
        farmer_id = user_id,
        input_payload = payload,
        prediction_type = ptype,
        prediction_result = result,
        explanation = explanation
    )
    db.session.add(pl)
    db.session.commit()
    return pl

@bp.route("/credit", methods=["POST"])
@jwt_required()
def predict_credit():
    claims = get_jwt()
    user_id = claims.get("sub")
    payload = request.json
    df = pd.DataFrame([payload])
    Xp = preprocessor.transform(df)
    proba = float(credit_model.predict_proba(Xp)[0,1])
    label = int(proba >= 0.5)
    explanation = []
    if shap_explainer is not None:
        try:
            shap_values = shap_explainer.shap_values(Xp)[1]
            arr = shap_values[0]
            feat_imp = []
            for name, val in zip(FEATURE_NAMES, arr):
                feat_imp.append({"feature": name, "impact": float(val)})
            explanation = sorted(feat_imp, key=lambda x: -abs(x["impact"]))[:8]
        except Exception as e:
            current_app.logger.error(f"SHAP error: {e}")
    result = {"probability": proba, "label": label}
    pl = save_prediction_log(user_id, payload, "credit", result, explanation)
    if proba < 0.25:
        fa = FraudAlert(user_id=user_id, prediction_log_id=pl.id, score=1.0, reason="Very low credit probability")
        db.session.add(fa); db.session.commit()
    return jsonify({"prediction": result, "explanation": explanation})

@bp.route("/yield", methods=["POST"])
@jwt_required()
def predict_yield():
    claims = get_jwt()
    user_id = claims.get("sub")
    payload = request.json
    df = pd.DataFrame([payload])
    Xp = preprocessor.transform(df)
    pred = float(yield_model.predict(Xp)[0])
    result = {"predicted_total_yield": pred}
    save_prediction_log(user_id, payload, "yield", result)
    return jsonify(result)

@bp.route("/crop", methods=["POST"])
@jwt_required()
def predict_crop():
    claims = get_jwt()
    user_id = claims.get("sub")
    payload = request.json
    df = pd.DataFrame([payload])
    Xp = preprocessor.transform(df)
    pred = crop_model.predict(Xp)[0]
    result = {"recommended_crop": str(pred)}
    save_prediction_log(user_id, payload, "crop", result)
    return jsonify(result)

@bp.route("/anomaly", methods=["POST"])
@jwt_required()
def predict_anomaly():
    claims = get_jwt()
    user_id = claims.get("sub")
    payload = request.json
    result_flag = 0
    try:
        iso_scaler_path = os.path.join(MODEL_DIR, "iso_scaler.joblib")
        if os.path.exists(iso_scaler_path):
            scaler = joblib.load(iso_scaler_path)
            numeric_cols = ['age','farm_size_acres','soil_ph','annual_rainfall_mm','drought_risk',
                            'num_prev_loans','prev_repayment_rate','estimated_total_yield','estimated_income','market_price']
            df_num = pd.DataFrame([payload])[numeric_cols].fillna(0)
            scaled = scaler.transform(df_num)
            is_anom = int(anomaly_model.predict(scaled)[0] == -1)
            result_flag = is_anom
        else:
            result_flag = 0
    except Exception as e:
        current_app.logger.error(f"Anomaly error: {e}")
    result = {"is_anomaly": int(result_flag)}
    save_prediction_log(user_id, payload, "anomaly", result)
    return jsonify(result)
