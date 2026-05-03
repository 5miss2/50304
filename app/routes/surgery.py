from flask import Blueprint, request, jsonify
from datetime import datetime
from app import db
from app.models.surgery_request import SurgeryRequest
from app.services.surgery_service import SurgeryService

surgery = Blueprint('surgery', __name__)

@surgery.route('/', methods=['GET'])
def get_surgeries():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    
    query = SurgeryRequest.query
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(SurgeryRequest.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'surgeries': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@surgery.route('/<int:surgery_id>', methods=['GET'])
def get_surgery(surgery_id):
    surgery_req = SurgeryRequest.query.get_or_404(surgery_id)
    return jsonify(surgery_req.to_dict())

@surgery.route('/', methods=['POST'])
def create_surgery():
    data = request.get_json()
    
    try:
        surgery_req = SurgeryService.create_request(data)
        return jsonify(surgery_req.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@surgery.route('/<int:surgery_id>', methods=['PUT'])
def update_surgery(surgery_id):
    surgery_req = SurgeryRequest.query.get_or_404(surgery_id)
    data = request.get_json()
    
    try:
        updated = SurgeryService.update_request(surgery_req, data)
        return jsonify(updated.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@surgery.route('/<int:surgery_id>/approve', methods=['POST'])
def approve_surgery(surgery_id):
    surgery_req = SurgeryRequest.query.get_or_404(surgery_id)
    
    try:
        approved = SurgeryService.approve_request(surgery_req)
        return jsonify(approved.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@surgery.route('/<int:surgery_id>/reject', methods=['POST'])
def reject_surgery(surgery_id):
    surgery_req = SurgeryRequest.query.get_or_404(surgery_id)
    data = request.get_json()
    reason = data.get('reason', '')
    
    try:
        rejected = SurgeryService.reject_request(surgery_req, reason)
        return jsonify(rejected.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@surgery.route('/<int:surgery_id>', methods=['DELETE'])
def delete_surgery(surgery_id):
    surgery_req = SurgeryRequest.query.get_or_404(surgery_id)
    
    try:
        db.session.delete(surgery_req)
        db.session.commit()
        return jsonify({'message': '手术申请已删除'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
