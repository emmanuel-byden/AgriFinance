from flask import Blueprint, jsonify

farmer_bp = Blueprint('farmer', __name__, url_prefix='/farmers')

@farmer_bp.route('/', methods=['GET'])
def list_farmers():
    # Placeholder
    return jsonify({'items': []})
