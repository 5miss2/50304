from datetime import datetime
from app import db

class SurgeryArchive(db.Model):
    __tablename__ = 'surgery_archives'
    
    id = db.Column(db.Integer, primary_key=True)
    archive_number = db.Column(db.String(50), unique=True, nullable=False)
    request_id = db.Column(db.Integer, db.ForeignKey('surgery_requests.id'))
    schedule_id = db.Column(db.Integer, db.ForeignKey('surgery_schedules.id'))
    
    patient_name = db.Column(db.String(100), nullable=False)
    patient_id = db.Column(db.String(50))
    diagnosis = db.Column(db.Text)
    surgery_type = db.Column(db.String(100), nullable=False)
    
    actual_start_time = db.Column(db.DateTime)
    actual_end_time = db.Column(db.DateTime)
    actual_duration = db.Column(db.Integer)
    
    surgeon = db.Column(db.String(100))
    anesthesiologist = db.Column(db.String(100))
    operating_room = db.Column(db.String(100))
    
    complications = db.Column(db.Text)
    outcome = db.Column(db.String(100))
    post_op_notes = db.Column(db.Text)
    
    supplies_used = db.Column(db.Text)
    equipment_used = db.Column(db.Text)
    
    status = db.Column(db.String(50), default='completed')
    archived_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'archive_number': self.archive_number,
            'request_id': self.request_id,
            'schedule_id': self.schedule_id,
            'patient_name': self.patient_name,
            'patient_id': self.patient_id,
            'diagnosis': self.diagnosis,
            'surgery_type': self.surgery_type,
            'actual_start_time': self.actual_start_time.isoformat() if self.actual_start_time else None,
            'actual_end_time': self.actual_end_time.isoformat() if self.actual_end_time else None,
            'actual_duration': self.actual_duration,
            'surgeon': self.surgeon,
            'anesthesiologist': self.anesthesiologist,
            'operating_room': self.operating_room,
            'complications': self.complications,
            'outcome': self.outcome,
            'post_op_notes': self.post_op_notes,
            'supplies_used': self.supplies_used,
            'equipment_used': self.equipment_used,
            'status': self.status,
            'archived_at': self.archived_at.isoformat() if self.archived_at else None
        }
