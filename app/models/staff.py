from datetime import datetime
from app import db

class Staff(db.Model):
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    staff_id = db.Column(db.String(50), unique=True, nullable=False)
    role = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    schedules = db.relationship('SurgerySchedule', 
                                  foreign_keys='SurgerySchedule.assistant_id',
                                  back_populates='assistant')
    anesthesia_schedules = db.relationship('SurgerySchedule',
                                            foreign_keys='SurgerySchedule.anesthesiologist_id',
                                            back_populates='anesthesiologist')
    nurse_schedules = db.relationship('SurgerySchedule',
                                       secondary='schedule_nurse',
                                       back_populates='nurses')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'staff_id': self.staff_id,
            'role': self.role,
            'department': self.department,
            'phone': self.phone,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
