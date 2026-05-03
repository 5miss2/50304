from datetime import datetime, date
from app import db
from app.models.surgery_archive import SurgeryArchive
from app.models.surgery_schedule import SurgerySchedule
from app.models.staff import Staff
from app.models.operating_room import OperatingRoom
from sqlalchemy import func

class ArchiveService:
    
    @staticmethod
    def generate_archive_number():
        today = datetime.now().strftime('%Y%m%d')
        count = SurgeryArchive.query.filter(
            SurgeryArchive.archive_number.like(f'ARC{today}%')
        ).count()
        return f'ARC{today}{count + 1:04d}'
    
    @staticmethod
    def create_archive(schedule, data):
        if schedule.status != 'completed':
            raise ValueError('只能归档已完成的排程')
        
        existing_archive = SurgeryArchive.query.filter_by(schedule_id=schedule.id).first()
        if existing_archive:
            raise ValueError('该排程已归档')
        
        request = schedule.request
        if not request:
            raise ValueError('找不到对应的手术申请')
        
        anesthesiologist_name = None
        if schedule.anesthesiologist_id:
            anesthesiologist = Staff.query.get(schedule.anesthesiologist_id)
            if anesthesiologist:
                anesthesiologist_name = anesthesiologist.name
        
        surgeon_name = None
        if request.surgeon_id:
            surgeon = Staff.query.get(request.surgeon_id)
            if surgeon:
                surgeon_name = surgeon.name
        
        room_name = None
        if schedule.operating_room_id:
            room = OperatingRoom.query.get(schedule.operating_room_id)
            if room:
                room_name = f"{room.room_number} - {room.name}" if room.name else room.room_number
        
        actual_start_time = data.get('actual_start_time')
        actual_end_time = data.get('actual_end_time')
        
        if isinstance(actual_start_time, str):
            actual_start_time = datetime.fromisoformat(actual_start_time)
        if isinstance(actual_end_time, str):
            actual_end_time = datetime.fromisoformat(actual_end_time)
        
        actual_duration = None
        if actual_start_time and actual_end_time:
            actual_duration = int((actual_end_time - actual_start_time).total_seconds() / 60)
        
        archive = SurgeryArchive(
            archive_number=ArchiveService.generate_archive_number(),
            request_id=request.id,
            schedule_id=schedule.id,
            patient_name=request.patient_name,
            patient_id=request.patient_id,
            diagnosis=request.diagnosis,
            surgery_type=request.surgery_type,
            actual_start_time=actual_start_time,
            actual_end_time=actual_end_time,
            actual_duration=actual_duration,
            surgeon=surgeon_name,
            anesthesiologist=anesthesiologist_name,
            operating_room=room_name,
            complications=data.get('complications'),
            outcome=data.get('outcome'),
            post_op_notes=data.get('post_op_notes'),
            supplies_used=data.get('supplies_used') or request.supplies_needed,
            equipment_used=data.get('equipment_used') or request.equipment_needed,
            status='completed'
        )
        
        db.session.add(archive)
        db.session.commit()
        
        return archive
    
    @staticmethod
    def get_statistics(start_date=None, end_date=None):
        query = SurgeryArchive.query
        
        if start_date:
            query = query.filter(SurgeryArchive.actual_start_time >= start_date)
        if end_date:
            query = query.filter(SurgeryArchive.actual_start_time <= end_date)
        
        total_surgeries = query.count()
        
        surgery_type_stats = db.session.query(
            SurgeryArchive.surgery_type,
            func.count(SurgeryArchive.id).label('count')
        )
        
        if start_date:
            surgery_type_stats = surgery_type_stats.filter(SurgeryArchive.actual_start_time >= start_date)
        if end_date:
            surgery_type_stats = surgery_type_stats.filter(SurgeryArchive.actual_start_time <= end_date)
        
        surgery_type_stats = surgery_type_stats.group_by(
            SurgeryArchive.surgery_type
        ).all()
        
        duration_stats = db.session.query(
            func.avg(SurgeryArchive.actual_duration).label('avg_duration'),
            func.min(SurgeryArchive.actual_duration).label('min_duration'),
            func.max(SurgeryArchive.actual_duration).label('max_duration')
        )
        
        if start_date:
            duration_stats = duration_stats.filter(SurgeryArchive.actual_start_time >= start_date)
        if end_date:
            duration_stats = duration_stats.filter(SurgeryArchive.actual_start_time <= end_date)
        
        duration_stats = duration_stats.first()
        
        outcome_stats = db.session.query(
            SurgeryArchive.outcome,
            func.count(SurgeryArchive.id).label('count')
        )
        
        if start_date:
            outcome_stats = outcome_stats.filter(SurgeryArchive.actual_start_time >= start_date)
        if end_date:
            outcome_stats = outcome_stats.filter(SurgeryArchive.actual_start_time <= end_date)
        
        outcome_stats = outcome_stats.group_by(
            SurgeryArchive.outcome
        ).all()
        
        return {
            'period': {
                'start_date': start_date.isoformat() if start_date else None,
                'end_date': end_date.isoformat() if end_date else None
            },
            'summary': {
                'total_surgeries': total_surgeries,
                'average_duration': round(float(duration_stats.avg_duration), 2) if duration_stats.avg_duration else 0,
                'min_duration': duration_stats.min_duration if duration_stats.min_duration else 0,
                'max_duration': duration_stats.max_duration if duration_stats.max_duration else 0
            },
            'surgery_types': [
                {'type': stat.surgery_type, 'count': stat.count}
                for stat in surgery_type_stats
            ],
            'outcomes': [
                {'outcome': stat.outcome, 'count': stat.count}
                for stat in outcome_stats
            ]
        }
