from flask import Blueprint, jsonify

buyer_bp = Blueprint('buyer', __name__, url_prefix='/buyers')

@buyer_bp.route('/', methods=['GET'])
def list_buyers():
    return jsonify({'items': []})
