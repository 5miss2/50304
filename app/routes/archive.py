from flask import Blueprint, request, jsonify
from datetime import datetime, date
from app import db
from app.models.surgery_archive import SurgeryArchive
from app.models.surgery_schedule import SurgerySchedule
from app.services.archive_service import ArchiveService

archive = Blueprint('archive', __name__)

@archive.route('/', methods=['GET'])
def get_archives():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    patient_name = request.args.get('patient_name')
    surgery_type = request.args.get('surgery_type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = SurgeryArchive.query
    
    if patient_name:
        query = query.filter(SurgeryArchive.patient_name.contains(patient_name))
    
    if surgery_type:
        query = query.filter_by(surgery_type=surgery_type)
    
    if start_date:
        try:
            query = query.filter(SurgeryArchive.actual_start_time >= date.fromisoformat(start_date))
        except ValueError:
            pass
    
    if end_date:
        try:
            query = query.filter(SurgeryArchive.actual_start_time <= date.fromisoformat(end_date))
        except ValueError:
            pass
    
    pagination = query.order_by(SurgeryArchive.archived_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'archives': [a.to_dict() for a in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@archive.route('/<int:archive_id>', methods=['GET'])
def get_archive(archive_id):
    archive_item = SurgeryArchive.query.get_or_404(archive_id)
    return jsonify(archive_item.to_dict())

@archive.route('/create', methods=['POST'])
def create_archive():
    data = request.get_json()
    schedule_id = data.get('schedule_id')
    
    if not schedule_id:
        return jsonify({'error': '需要提供排程ID'}), 400
    
    schedule = SurgerySchedule.query.get(schedule_id)
    if not schedule:
        return jsonify({'error': '排程不存在'}), 404
    
    try:
        archive_item = ArchiveService.create_archive(schedule, data)
        return jsonify(archive_item.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@archive.route('/<int:archive_id>', methods=['PUT'])
def update_archive(archive_id):
    archive_item = SurgeryArchive.query.get_or_404(archive_id)
    data = request.get_json()
    
    for key, value in data.items():
        if hasattr(archive_item, key) and key not in ['id', 'archive_number', 'archived_at']:
            setattr(archive_item, key, value)
    
    db.session.commit()
    return jsonify(archive_item.to_dict())

@archive.route('/statistics', methods=['GET'])
def get_statistics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    try:
        if start_date:
            start_date = date.fromisoformat(start_date)
        if end_date:
            end_date = date.fromisoformat(end_date)
    except ValueError:
        return jsonify({'error': '无效的日期格式'}), 400
    
    try:
        stats = ArchiveService.get_statistics(start_date, end_date)
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 400
