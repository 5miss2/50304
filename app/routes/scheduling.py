from flask import Blueprint, request, jsonify
from datetime import datetime, date
from app import db
from app.models.surgery_schedule import SurgerySchedule
from app.models.surgery_request import SurgeryRequest
from app.services.scheduling_service import SchedulingService

scheduling = Blueprint('scheduling', __name__)

@scheduling.route('/', methods=['GET'])
def get_schedules():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    scheduled_date = request.args.get('scheduled_date')
    status = request.args.get('status')
    operating_room_id = request.args.get('operating_room_id', type=int)
    
    query = SurgerySchedule.query
    
    if scheduled_date:
        try:
            query = query.filter_by(scheduled_date=date.fromisoformat(scheduled_date))
        except ValueError:
            return jsonify({'error': '无效的日期格式'}), 400
    
    if status:
        query = query.filter_by(status=status)
    
    if operating_room_id:
        query = query.filter_by(operating_room_id=operating_room_id)
    
    pagination = query.order_by(SurgerySchedule.scheduled_date, SurgerySchedule.start_time).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'schedules': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@scheduling.route('/<int:schedule_id>', methods=['GET'])
def get_schedule(schedule_id):
    schedule = SurgerySchedule.query.get_or_404(schedule_id)
    return jsonify(schedule.to_dict())

@scheduling.route('/check-conflicts', methods=['POST'])
def check_conflicts():
    data = request.get_json()
    
    try:
        conflicts = SchedulingService.check_resource_conflicts(data)
        return jsonify({
            'has_conflicts': len(conflicts) > 0,
            'conflicts': conflicts
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@scheduling.route('/auto-schedule', methods=['POST'])
def auto_schedule():
    data = request.get_json()
    request_id = data.get('request_id')
    
    if not request_id:
        return jsonify({'error': '需要提供手术申请ID'}), 400
    
    surgery_req = SurgeryRequest.query.get(request_id)
    if not surgery_req:
        return jsonify({'error': '手术申请不存在'}), 404
    
    preferred_date = data.get('preferred_date')
    if preferred_date:
        try:
            preferred_date = date.fromisoformat(preferred_date)
        except ValueError:
            return jsonify({'error': '无效的日期格式'}), 400
    
    try:
        schedule = SchedulingService.auto_schedule(surgery_req, preferred_date)
        return jsonify(schedule.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@scheduling.route('/', methods=['POST'])
def create_schedule():
    data = request.get_json()
    
    try:
        schedule = SchedulingService.create_schedule(data)
        return jsonify(schedule.to_dict()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@scheduling.route('/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    schedule = SurgerySchedule.query.get_or_404(schedule_id)
    data = request.get_json()
    
    try:
        updated = SchedulingService.update_schedule(schedule, data)
        return jsonify(updated.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@scheduling.route('/<int:schedule_id>/cancel', methods=['POST'])
def cancel_schedule(schedule_id):
    schedule = SurgerySchedule.query.get_or_404(schedule_id)
    
    try:
        cancelled = SchedulingService.cancel_schedule(schedule)
        return jsonify(cancelled.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@scheduling.route('/daily-view', methods=['GET'])
def daily_view():
    scheduled_date = request.args.get('date')
    
    if not scheduled_date:
        scheduled_date = date.today().isoformat()
    
    try:
        view_data = SchedulingService.get_daily_view(date.fromisoformat(scheduled_date))
        return jsonify(view_data)
    except ValueError:
        return jsonify({'error': '无效的日期格式'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400
