from datetime import datetime
from app import db

class MedicalEquipment(db.Model):
    __tablename__ = 'medical_equipment'
    
    id = db.Column(db.Integer, primary_key=True)
    equipment_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50))
    model = db.Column(db.String(100))
    manufacturer = db.Column(db.String(100))
    status = db.Column(db.String(50), default='available')
    location = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    schedules = db.relationship('SurgerySchedule',
                                  secondary='schedule_equipment',
                                  back_populates='equipment')
    
    def to_dict(self):
        return {
            'id': self.id,
            'equipment_id': self.equipment_id,
            'name': self.name,
            'type': self.type,
            'model': self.model,
            'manufacturer': self.manufacturer,
            'status': self.status,
            'location': self.location,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
