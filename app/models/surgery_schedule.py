from datetime import datetime
from app import db

class ScheduleNurse(db.Model):
    __tablename__ = 'schedule_nurse'
    
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('surgery_schedules.id'))
    nurse_id = db.Column(db.Integer, db.ForeignKey('staff.id'))

class ScheduleEquipment(db.Model):
    __tablename__ = 'schedule_equipment'
    
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('surgery_schedules.id'))
    equipment_id = db.Column(db.Integer, db.ForeignKey('medical_equipment.id'))

class SurgerySchedule(db.Model):
    __tablename__ = 'surgery_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    schedule_number = db.Column(db.String(50), unique=True, nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('surgery_requests.id'))
    operating_room_id = db.Column(db.Integer, db.ForeignKey('operating_rooms.id'))
    anesthesiologist_id = db.Column(db.Integer, db.ForeignKey('staff.id'))
    assistant_id = db.Column(db.Integer, db.ForeignKey('staff.id'))
    
    scheduled_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time)
    estimated_duration = db.Column(db.Integer)
    actual_duration = db.Column(db.Integer)
    transition_time = db.Column(db.Integer, default=30)
    
    status = db.Column(db.String(50), default='scheduled')
    remarks = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    request = db.relationship('SurgeryRequest', back_populates='schedule')
    operating_room = db.relationship('OperatingRoom', back_populates='schedules')
    anesthesiologist = db.relationship('Staff', foreign_keys=[anesthesiologist_id], back_populates='anesthesia_schedules')
    assistant = db.relationship('Staff', foreign_keys=[assistant_id], back_populates='schedules')
    nurses = db.relationship('Staff', secondary='schedule_nurse', back_populates='nurse_schedules')
    equipment = db.relationship('MedicalEquipment', secondary='schedule_equipment', back_populates='schedules')
    
    def to_dict(self):
        return {
            'id': self.id,
            'schedule_number': self.schedule_number,
            'request_id': self.request_id,
            'operating_room_id': self.operating_room_id,
            'anesthesiologist_id': self.anesthesiologist_id,
            'assistant_id': self.assistant_id,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'start_time': str(self.start_time) if self.start_time else None,
            'end_time': str(self.end_time) if self.end_time else None,
            'estimated_duration': self.estimated_duration,
            'actual_duration': self.actual_duration,
            'transition_time': self.transition_time,
            'status': self.status,
            'remarks': self.remarks,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
