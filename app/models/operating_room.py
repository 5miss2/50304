from datetime import datetime
from app import db

class OperatingRoom(db.Model):
    __tablename__ = 'operating_rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100))
    floor = db.Column(db.String(50))
    building = db.Column(db.String(100))
    room_type = db.Column(db.String(50))
    capacity = db.Column(db.Integer, default=1)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    schedules = db.relationship('SurgerySchedule', back_populates='operating_room')
    
    def to_dict(self):
        return {
            'id': self.id,
            'room_number': self.room_number,
            'name': self.name,
            'floor': self.floor,
            'building': self.building,
            'room_type': self.room_type,
            'capacity': self.capacity,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
