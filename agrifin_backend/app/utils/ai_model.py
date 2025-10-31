from config import Config
import os, json, joblib, numpy as np, pandas as pd

# Resolve model directory (supports fallback to project-level ml/models/...)
MODEL_DIR_ENV = Config.AGRIFIN_MODEL_DIR
MODEL_DIR_FALLBACK = os.path.abspath(os.path.join(os.getcwd(), 'ml', 'models', 'agrifin_ai_assister'))
MODEL_DIR = MODEL_DIR_ENV if os.path.exists(MODEL_DIR_ENV) else MODEL_DIR_FALLBACK

# Lazy load
_pre = _credit = _yield = _crop = _iso = _iso_scaler = None
_feat_names = None


def _load():
    global _pre, _credit, _yield, _crop, _iso, _iso_scaler, _feat_names
    if _pre is None:
        _pre = joblib.load(os.path.join(MODEL_DIR, 'preprocessor.joblib'))
    if _credit is None:
        _credit = joblib.load(os.path.join(MODEL_DIR, 'agrifin_credit_model.pkl'))
    if _yield is None:
        _yield = joblib.load(os.path.join(MODEL_DIR, 'agrifin_yield_model.pkl'))
    if _crop is None:
        _crop = joblib.load(os.path.join(MODEL_DIR, 'agrifin_crop_model.pkl'))
    if _iso is None:
        iso_path = os.path.join(MODEL_DIR, 'agrifin_anomaly_model.joblib')
        _iso = joblib.load(iso_path) if os.path.exists(iso_path) else None
    if _iso_scaler is None:
        scaler_path = os.path.join(MODEL_DIR, 'iso_scaler.joblib')
        _iso_scaler = joblib.load(scaler_path) if os.path.exists(scaler_path) else None
    if _feat_names is None:
        fnp = os.path.join(MODEL_DIR, 'feature_names.json')
        _feat_names = json.load(open(fnp)) if os.path.exists(fnp) else []


def _map_input(d: dict) -> pd.DataFrame:
    age = d.get('age', 35)
    gender = d.get('gender', 'M')
    farm_size_acres = float(d.get('farm_size_acres', d.get('farm_size', 1.0)))
    region = d.get('region', 'Rift')
    soil_ph = float(d.get('soil_ph', 6.5))
    irrigation = int(d.get('irrigation', 0))
    coop_member = int(d.get('coop_member', d.get('sacco_member', 0)))
    crop = d.get('crop', d.get('crop_type', 'maize'))
    annual_rainfall_mm = float(d.get('annual_rainfall_mm', 900))
    drought_risk = float(d.get('drought_risk', max(0.0, min(1.0, 1 - (annual_rainfall_mm/1200)))))
    num_prev_loans = int(d.get('num_prev_loans', d.get('total_loans', 0)))
    prev_repayment_rate = float(d.get('prev_repayment_rate', d.get('repayment_rate', 0.7)))
    collateral_type = int(d.get('collateral_type', 1 if int(d.get('is_verified', 0)) == 1 else 0))
    estimated_total_yield = float(d.get('estimated_total_yield', farm_size_acres * float(d.get('average_yield', 1.0))))
    market_price = float(d.get('market_price', 30.0 * float(d.get('market_price_index', 1.0))))
    estimated_income = float(d.get('estimated_income', estimated_total_yield * market_price))

    row = {
        'age': age,
        'gender': gender,
        'farm_size_acres': farm_size_acres,
        'region': region,
        'soil_ph': soil_ph,
        'irrigation': irrigation,
        'coop_member': coop_member,
        'crop': crop,
        'annual_rainfall_mm': annual_rainfall_mm,
        'drought_risk': drought_risk,
        'num_prev_loans': num_prev_loans,
        'prev_repayment_rate': prev_repayment_rate,
        'collateral_type': collateral_type,
        'estimated_total_yield': estimated_total_yield,
        'estimated_income': estimated_income,
        'market_price': market_price,
    }
    return pd.DataFrame([row])


def predict_credit(payload: dict):
    _load()
    X = _map_input(payload)
    Xt = _pre.transform(X)
    proba = float(_credit.predict_proba(Xt)[:, 1][0])
    label = int(proba >= 0.5)
    explanation = []
    if _feat_names:
        # Simple placeholder explanation
        explanation = [
            {"feature": "estimated_income", "impact": X.iloc[0]['estimated_income']},
            {"feature": "prev_repayment_rate", "impact": X.iloc[0]['prev_repayment_rate']},
            {"feature": "drought_risk", "impact": X.iloc[0]['drought_risk']},
        ]
    return {"probability": proba, "label": label}, explanation


def predict_yield(payload: dict):
    _load()
    X = _map_input(payload)
    Xt = _pre.transform(X)
    y = float(_yield.predict(Xt)[0])
    return {"predicted_total_yield": y}


def predict_crop(payload: dict):
    _load()
    X = _map_input(payload)
    Xt = _pre.transform(X)
    c = str(_crop.predict(Xt)[0])
    return {"recommended_crop": c}


def predict_anomaly(payload: dict):
    _load()
    if _iso is None or _iso_scaler is None:
        return {"is_anomaly": 0}
    # Minimal numeric vector; in real use, align with iso_columns
    cols = ['age','farm_size_acres','soil_ph','annual_rainfall_mm','drought_risk',
            'num_prev_loans','prev_repayment_rate','estimated_total_yield','estimated_income','market_price']
    Xn = _map_input(payload)[cols].fillna(0)
    Xs = _iso_scaler.transform(Xn)
    flag = int(_iso.predict(Xs)[0] == -1)
    return {"is_anomaly": flag}
