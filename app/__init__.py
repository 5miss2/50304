from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from config import config

db = SQLAlchemy()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    CORS(app)
    
    from app.models.staff import Staff
    from app.models.operating_room import OperatingRoom
    from app.models.medical_equipment import MedicalEquipment
    from app.models.surgery_request import SurgeryRequest
    from app.models.surgery_schedule import SurgerySchedule, ScheduleNurse, ScheduleEquipment
    from app.models.supply_item import SupplyItem
    from app.models.surgery_archive import SurgeryArchive
    
    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.routes.surgery import surgery as surgery_blueprint
    app.register_blueprint(surgery_blueprint, url_prefix='/api/surgeries')
    
    from app.routes.resources import resources as resources_blueprint
    app.register_blueprint(resources_blueprint, url_prefix='/api/resources')
    
    from app.routes.scheduling import scheduling as scheduling_blueprint
    app.register_blueprint(scheduling_blueprint, url_prefix='/api/scheduling')
    
    from app.routes.supplies import supplies as supplies_blueprint
    app.register_blueprint(supplies_blueprint, url_prefix='/api/supplies')
    
    from app.routes.archive import archive as archive_blueprint
    app.register_blueprint(archive_blueprint, url_prefix='/api/archive')
    
    with app.app_context():
        db.create_all()
    
    return app
