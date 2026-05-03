from flask import Blueprint, request, jsonify
from app import db
from app.models.staff import Staff
from app.models.operating_room import OperatingRoom
from app.models.medical_equipment import MedicalEquipment

resources = Blueprint('resources', __name__)

@resources.route('/staff', methods=['GET'])
def get_staff():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    role = request.args.get('role')
    is_active = request.args.get('is_active')
    
    query = Staff.query
    if role:
        query = query.filter_by(role=role)
    if is_active is not None:
        query = query.filter_by(is_active=is_active.lower() == 'true')
    
    pagination = query.order_by(Staff.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'staff': [s.to_dict() for s in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@resources.route('/staff', methods=['POST'])
def create_staff():
    data = request.get_json()
    
    existing = Staff.query.filter_by(staff_id=data.get('staff_id')).first()
    if existing:
        return jsonify({'error': '工号已存在'}), 400
    
    staff = Staff(
        name=data.get('name'),
        staff_id=data.get('staff_id'),
        role=data.get('role'),
        department=data.get('department'),
        phone=data.get('phone'),
        email=data.get('email')
    )
    
    db.session.add(staff)
    db.session.commit()
    
    return jsonify(staff.to_dict()), 201

@resources.route('/staff/<int:staff_id>', methods=['PUT'])
def update_staff(staff_id):
    staff = Staff.query.get_or_404(staff_id)
    data = request.get_json()
    
    for key, value in data.items():
        if hasattr(staff, key):
            setattr(staff, key, value)
    
    db.session.commit()
    return jsonify(staff.to_dict())

@resources.route('/staff/<int:staff_id>', methods=['DELETE'])
def delete_staff(staff_id):
    staff = Staff.query.get_or_404(staff_id)
    
    staff.is_active = False
    db.session.commit()
    
    return jsonify({'message': '人员已停用'})

@resources.route('/operating-rooms', methods=['GET'])
def get_operating_rooms():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    is_active = request.args.get('is_active')
    
    query = OperatingRoom.query
    if is_active is not None:
        query = query.filter_by(is_active=is_active.lower() == 'true')
    
    pagination = query.order_by(OperatingRoom.room_number).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'operating_rooms': [r.to_dict() for r in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@resources.route('/operating-rooms', methods=['POST'])
def create_operating_room():
    data = request.get_json()
    
    existing = OperatingRoom.query.filter_by(room_number=data.get('room_number')).first()
    if existing:
        return jsonify({'error': '手术间号已存在'}), 400
    
    room = OperatingRoom(
        room_number=data.get('room_number'),
        name=data.get('name'),
        floor=data.get('floor'),
        building=data.get('building'),
        room_type=data.get('room_type'),
        capacity=data.get('capacity', 1)
    )
    
    db.session.add(room)
    db.session.commit()
    
    return jsonify(room.to_dict()), 201

@resources.route('/equipment', methods=['GET'])
def get_equipment():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    type = request.args.get('type')
    status = request.args.get('status')
    
    query = MedicalEquipment.query
    if type:
        query = query.filter_by(type=type)
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(MedicalEquipment.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'equipment': [e.to_dict() for e in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@resources.route('/equipment', methods=['POST'])
def create_equipment():
    data = request.get_json()
    
    existing = MedicalEquipment.query.filter_by(equipment_id=data.get('equipment_id')).first()
    if existing:
        return jsonify({'error': '设备编号已存在'}), 400
    
    equipment = MedicalEquipment(
        equipment_id=data.get('equipment_id'),
        name=data.get('name'),
        type=data.get('type'),
        model=data.get('model'),
        manufacturer=data.get('manufacturer'),
        location=data.get('location')
    )
    
    db.session.add(equipment)
    db.session.commit()
    
    return jsonify(equipment.to_dict()), 201
