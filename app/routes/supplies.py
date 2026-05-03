from flask import Blueprint, request, jsonify
from app import db
from app.models.supply_item import SupplyItem
from app.services.supply_service import SupplyService

supplies = Blueprint('supplies', __name__)

@supplies.route('/items', methods=['GET'])
def get_supply_items():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category = request.args.get('category')
    low_stock = request.args.get('low_stock', type=bool)
    
    query = SupplyItem.query
    
    if category:
        query = query.filter_by(category=category)
    
    if low_stock:
        query = query.filter(SupplyItem.current_stock <= SupplyItem.min_stock)
    
    pagination = query.order_by(SupplyItem.name).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'items': [i.to_dict() for i in pagination.items],
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

@supplies.route('/items', methods=['POST'])
def create_supply_item():
    data = request.get_json()
    
    existing = SupplyItem.query.filter_by(item_code=data.get('item_code')).first()
    if existing:
        return jsonify({'error': '物料编码已存在'}), 400
    
    item = SupplyItem(
        item_code=data.get('item_code'),
        name=data.get('name'),
        category=data.get('category'),
        unit=data.get('unit'),
        current_stock=data.get('current_stock', 0),
        min_stock=data.get('min_stock', 0),
        location=data.get('location'),
        supplier=data.get('supplier')
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify(item.to_dict()), 201

@supplies.route('/items/<int:item_id>', methods=['PUT'])
def update_supply_item(item_id):
    item = SupplyItem.query.get_or_404(item_id)
    data = request.get_json()
    
    for key, value in data.items():
        if hasattr(item, key):
            setattr(item, key, value)
    
    db.session.commit()
    return jsonify(item.to_dict())

@supplies.route('/check-stock', methods=['POST'])
def check_stock():
    data = request.get_json()
    supplies_needed = data.get('supplies_needed', [])
    
    if not supplies_needed:
        return jsonify({'error': '需要提供物料清单'}), 400
    
    try:
        stock_status = SupplyService.check_stock_availability(supplies_needed)
        return jsonify(stock_status)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@supplies.route('/reserve', methods=['POST'])
def reserve_supplies():
    data = request.get_json()
    schedule_id = data.get('schedule_id')
    supplies_needed = data.get('supplies_needed', [])
    
    if not schedule_id or not supplies_needed:
        return jsonify({'error': '需要提供排程ID和物料清单'}), 400
    
    try:
        result = SupplyService.reserve_supplies(schedule_id, supplies_needed)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@supplies.route('/release/<int:schedule_id>', methods=['POST'])
def release_supplies(schedule_id):
    try:
        result = SupplyService.release_reserved_supplies(schedule_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@supplies.route('/alerts', methods=['GET'])
def get_alerts():
    try:
        alerts = SupplyService.get_low_stock_alerts()
        return jsonify({'alerts': alerts})
    except Exception as e:
        return jsonify({'error': str(e)}), 400
