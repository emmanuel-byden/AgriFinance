from flask import Blueprint, jsonify

finance_bp = Blueprint('finance', __name__, url_prefix='/finance')

@finance_bp.route('/loans', methods=['GET'])
def list_loans():
    return jsonify({'items': []})
