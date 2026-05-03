from datetime import datetime
from app import db

class SurgeryRequest(db.Model):
    __tablename__ = 'surgery_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_number = db.Column(db.String(50), unique=True, nullable=False)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_id = db.Column(db.String(50))
    diagnosis = db.Column(db.Text)
    surgery_type = db.Column(db.String(100), nullable=False)
    surgery_level = db.Column(db.String(50))
    department = db.Column(db.String(100))
    surgeon_id = db.Column(db.Integer, db.ForeignKey('staff.id'))
    preferred_date = db.Column(db.Date)
    urgency = db.Column(db.String(50), default='normal')
    estimated_duration = db.Column(db.Integer)
    special_requirements = db.Column(db.Text)
    equipment_needed = db.Column(db.Text)
    supplies_needed = db.Column(db.Text)
    status = db.Column(db.String(50), default='pending')
    rejection_reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    schedule = db.relationship('SurgerySchedule', uselist=False, back_populates='request')
    
    def to_dict(self):
        return {
            'id': self.id,
            'request_number': self.request_number,
            'patient_name': self.patient_name,
            'patient_id': self.patient_id,
            'diagnosis': self.diagnosis,
            'surgery_type': self.surgery_type,
            'surgery_level': self.surgery_level,
            'department': self.department,
            'surgeon_id': self.surgeon_id,
            'preferred_date': self.preferred_date.isoformat() if self.preferred_date else None,
            'urgency': self.urgency,
            'estimated_duration': self.estimated_duration,
            'special_requirements': self.special_requirements,
            'equipment_needed': self.equipment_needed,
            'supplies_needed': self.supplies_needed,
            'status': self.status,
            'rejection_reason': self.rejection_reason,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
