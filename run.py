from app import create_app, db
from app.models.staff import Staff
from app.models.operating_room import OperatingRoom
from app.models.medical_equipment import MedicalEquipment
from app.models.supply_item import SupplyItem

app = create_app('development')

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Staff': Staff,
        'OperatingRoom': OperatingRoom,
        'MedicalEquipment': MedicalEquipment,
        'SupplyItem': SupplyItem
    }

@app.cli.command()
def init_db():
    db.create_all()
    print('数据库初始化完成')

@app.cli.command()
def seed_data():
    from datetime import date
    
    staffs = [
        Staff(name='张医生', staff_id='DOC001', role='外科医师', department='外科', phone='13800138001'),
        Staff(name='李医生', staff_id='DOC002', role='主治医师', department='外科', phone='13800138002'),
        Staff(name='王医生', staff_id='DOC003', role='麻醉医师', department='麻醉科', phone='13800138003'),
        Staff(name='赵医生', staff_id='DOC004', role='麻醉医师', department='麻醉科', phone='13800138004'),
        Staff(name='陈护士', staff_id='NUR001', role='手术室护士', department='手术室', phone='13800138005'),
        Staff(name='刘护士', staff_id='NUR002', role='手术室护士', department='手术室', phone='13800138006'),
    ]
    
    for staff in staffs:
        existing = Staff.query.filter_by(staff_id=staff.staff_id).first()
        if not existing:
            db.session.add(staff)
    
    rooms = [
        OperatingRoom(room_number='OR001', name='第一手术室', floor='5楼', building='住院部', room_type='综合手术室', capacity=1),
        OperatingRoom(room_number='OR002', name='第二手术室', floor='5楼', building='住院部', room_type='综合手术室', capacity=1),
        OperatingRoom(room_number='OR003', name='第三手术室', floor='5楼', building='住院部', room_type='急诊手术室', capacity=1),
        OperatingRoom(room_number='OR004', name='第四手术室', floor='6楼', building='住院部', room_type='专科手术室', capacity=1),
    ]
    
    for room in rooms:
        existing = OperatingRoom.query.filter_by(room_number=room.room_number).first()
        if not existing:
            db.session.add(room)
    
    equipment = [
        MedicalEquipment(equipment_id='EQ001', name='手术显微镜', type='光学设备', model='SM-2000', manufacturer='德国蔡司', status='available', location='设备库'),
        MedicalEquipment(equipment_id='EQ002', name='电刀', type='手术器械', model='ES-300', manufacturer='美国柯惠', status='available', location='设备库'),
        MedicalEquipment(equipment_id='EQ003', name='腹腔镜', type='内窥镜', model='LS-1000', manufacturer='日本奥林巴斯', status='available', location='设备库'),
        MedicalEquipment(equipment_id='EQ004', name='C型臂X光机', type='影像设备', model='CX-500', manufacturer='飞利浦', status='available', location='设备库'),
    ]
    
    for eq in equipment:
        existing = MedicalEquipment.query.filter_by(equipment_id=eq.equipment_id).first()
        if not existing:
            db.session.add(eq)
    
    supplies = [
        SupplyItem(item_code='SUP001', name='一次性手术包', category='手术耗材', unit='包', current_stock=50, min_stock=10, location='耗材库'),
        SupplyItem(item_code='SUP002', name='无菌手套', category='防护用品', unit='盒', current_stock=100, min_stock=20, location='耗材库'),
        SupplyItem(item_code='SUP003', name='缝合线', category='手术耗材', unit='包', current_stock=30, min_stock=15, location='耗材库'),
        SupplyItem(item_code='SUP004', name='纱布', category='手术耗材', unit='包', current_stock=80, min_stock=30, location='耗材库'),
        SupplyItem(item_code='SUP005', name='麻醉药品', category='药品', unit='支', current_stock=5, min_stock=10, location='药品库'),
    ]
    
    for sup in supplies:
        existing = SupplyItem.query.filter_by(item_code=sup.item_code).first()
        if not existing:
            db.session.add(sup)
    
    db.session.commit()
    print('测试数据填充完成')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
