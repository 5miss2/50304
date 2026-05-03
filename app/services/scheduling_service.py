from datetime import datetime, date, time, timedelta
from app import db
from app.models.surgery_schedule import SurgerySchedule
from app.models.operating_room import OperatingRoom
from app.models.staff import Staff
from app.models.medical_equipment import MedicalEquipment
from app.models.surgery_request import SurgeryRequest

class SchedulingService:
    
    @staticmethod
    def generate_schedule_number():
        today = datetime.now().strftime('%Y%m%d')
        count = SurgerySchedule.query.filter(
            SurgerySchedule.schedule_number.like(f'SCH{today}%')
        ).count()
        return f'SCH{today}{count + 1:04d}'
    
    @staticmethod
    def parse_time(time_val):
        if isinstance(time_val, str):
            for fmt in ['%H:%M', '%H:%M:%S', '%H:%M:%S.%f']:
                try:
                    return datetime.strptime(time_val, fmt).time()
                except ValueError:
                    continue
        return time_val
    
    @staticmethod
    def check_resource_conflicts(data):
        operating_room_id = data.get('operating_room_id')
        scheduled_date = data.get('scheduled_date')
        start_time = SchedulingService.parse_time(data.get('start_time'))
        end_time = SchedulingService.parse_time(data.get('end_time'))
        anesthesiologist_id = data.get('anesthesiologist_id')
        assistant_id = data.get('assistant_id')
        nurse_ids = data.get('nurse_ids', [])
        equipment_ids = data.get('equipment_ids', [])
        exclude_schedule_id = data.get('exclude_schedule_id')
        
        if not all([operating_room_id, scheduled_date, start_time]):
            raise ValueError('缺少必要的冲突检查参数')
        
        if isinstance(scheduled_date, str):
            scheduled_date = date.fromisoformat(scheduled_date)
        
        conflicts = []
        
        query = SurgerySchedule.query.filter(
            SurgerySchedule.scheduled_date == scheduled_date,
            SurgerySchedule.status.in_(['scheduled', 'in_progress'])
        )
        
        if exclude_schedule_id:
            query = query.filter(SurgerySchedule.id != exclude_schedule_id)
        
        existing_schedules = query.all()
        
        for schedule in existing_schedules:
            schedule_start = datetime.combine(scheduled_date, schedule.start_time)
            schedule_end = datetime.combine(scheduled_date, schedule.end_time) if schedule.end_time else schedule_start + timedelta(minutes=schedule.estimated_duration or 60)
            
            check_start = datetime.combine(scheduled_date, start_time)
            check_end = datetime.combine(scheduled_date, end_time) if end_time else check_start + timedelta(minutes=data.get('estimated_duration', 60))
            
            if (check_start < schedule_end) and (check_end > schedule_start):
                if schedule.operating_room_id == operating_room_id:
                    conflicts.append({
                        'type': 'operating_room',
                        'resource_id': operating_room_id,
                        'message': f'手术间在该时间段已被占用: {schedule.schedule_number}',
                        'conflicting_schedule': schedule.to_dict()
                    })
                
                if anesthesiologist_id and schedule.anesthesiologist_id == anesthesiologist_id:
                    conflicts.append({
                        'type': 'anesthesiologist',
                        'resource_id': anesthesiologist_id,
                        'message': f'麻醉医师在该时间段已被占用',
                        'conflicting_schedule': schedule.to_dict()
                    })
                
                if assistant_id and schedule.assistant_id == assistant_id:
                    conflicts.append({
                        'type': 'assistant',
                        'resource_id': assistant_id,
                        'message': f'手术医师在该时间段已被占用',
                        'conflicting_schedule': schedule.to_dict()
                    })
        
        return conflicts
    
    @staticmethod
    def estimate_duration(surgery_type, surgery_level=None):
        base_durations = {
            '阑尾切除术': 60,
            '胆囊切除术': 90,
            '疝气修补术': 60,
            '剖宫产术': 60,
            '子宫肌瘤切除术': 90,
            '骨折内固定术': 120,
            '关节置换术': 180,
            '开颅手术': 240,
            '心脏手术': 300,
            '普通手术': 90
        }
        
        duration = base_durations.get(surgery_type, 90)
        
        if surgery_level:
            level_multipliers = {
                '一级': 0.8,
                '二级': 1.0,
                '三级': 1.3,
                '四级': 1.6
            }
            duration = int(duration * level_multipliers.get(surgery_level, 1.0))
        
        return duration
    
    @staticmethod
    def get_available_slots(scheduled_date, operating_room_id=None, duration=90):
        if isinstance(scheduled_date, str):
            scheduled_date = date.fromisoformat(scheduled_date)
        
        work_start = time(8, 0)
        work_end = time(18, 0)
        transition_time = 30
        
        available_slots = []
        
        if operating_room_id:
            rooms = OperatingRoom.query.filter_by(id=operating_room_id, is_active=True).all()
        else:
            rooms = OperatingRoom.query.filter_by(is_active=True).all()
        
        for room in rooms:
            room_schedules = SurgerySchedule.query.filter(
                SurgerySchedule.scheduled_date == scheduled_date,
                SurgerySchedule.operating_room_id == room.id,
                SurgerySchedule.status.in_(['scheduled', 'in_progress'])
            ).order_by(SurgerySchedule.start_time).all()
            
            current_time = work_start
            current_dt = datetime.combine(scheduled_date, current_time)
            
            for schedule in room_schedules:
                schedule_start = schedule.start_time
                schedule_start_dt = datetime.combine(scheduled_date, schedule_start)
                
                if current_dt < schedule_start_dt:
                    gap_minutes = int((schedule_start_dt - current_dt).total_seconds() / 60)
                    if gap_minutes >= duration:
                        slots_available = (gap_minutes - duration) // (duration + transition_time) + 1
                        for i in range(slots_available):
                            slot_start_dt = current_dt + timedelta(minutes=i * (duration + transition_time))
                            slot_end_dt = slot_start_dt + timedelta(minutes=duration)
                            
                            if slot_end_dt.time() <= work_end:
                                available_slots.append({
                                    'operating_room_id': room.id,
                                    'operating_room_number': room.room_number,
                                    'operating_room_name': room.name,
                                    'scheduled_date': scheduled_date.isoformat(),
                                    'start_time': slot_start_dt.time().strftime('%H:%M'),
                                    'end_time': slot_end_dt.time().strftime('%H:%M'),
                                    'duration': duration
                                })
                
                if schedule.end_time:
                    schedule_end_dt = datetime.combine(scheduled_date, schedule.end_time)
                else:
                    schedule_end_dt = schedule_start_dt + timedelta(minutes=schedule.estimated_duration or 60)
                
                current_dt = schedule_end_dt + timedelta(minutes=transition_time)
                current_time = current_dt.time()
            
            end_dt = datetime.combine(scheduled_date, work_end)
            if current_dt < end_dt:
                remaining_minutes = int((end_dt - current_dt).total_seconds() / 60)
                if remaining_minutes >= duration:
                    slots_available = (remaining_minutes - duration) // (duration + transition_time) + 1
                    for i in range(slots_available):
                        slot_start_dt = current_dt + timedelta(minutes=i * (duration + transition_time))
                        slot_end_dt = slot_start_dt + timedelta(minutes=duration)
                        
                        if slot_end_dt.time() <= work_end:
                            available_slots.append({
                                'operating_room_id': room.id,
                                'operating_room_number': room.room_number,
                                'operating_room_name': room.name,
                                'scheduled_date': scheduled_date.isoformat(),
                                'start_time': slot_start_dt.time().strftime('%H:%M'),
                                'end_time': slot_end_dt.time().strftime('%H:%M'),
                                'duration': duration
                            })
        
        return available_slots
    
    @staticmethod
    def auto_schedule(surgery_request, preferred_date=None):
        if surgery_request.status != 'approved':
            raise ValueError('只能排程已审批的手术申请')
        
        if surgery_request.schedule:
            raise ValueError('该手术申请已排程')
        
        duration = surgery_request.estimated_duration or SchedulingService.estimate_duration(
            surgery_request.surgery_type,
            surgery_request.surgery_level
        )
        
        search_dates = []
        if preferred_date:
            search_dates.append(preferred_date)
        else:
            today = date.today()
            for i in range(14):
                search_date = today + timedelta(days=i + 1)
                if search_date.weekday() < 5:
                    search_dates.append(search_date)
        
        available_slots = []
        for search_date in search_dates:
            slots = SchedulingService.get_available_slots(search_date, duration=duration)
            available_slots.extend(slots)
            if slots:
                break
        
        if not available_slots:
            raise ValueError('没有找到可用的排程时段')
        
        selected_slot = available_slots[0]
        
        anesthesiologists = Staff.query.filter_by(role='麻醉医师', is_active=True).all()
        selected_anesthesiologist = anesthesiologists[0] if anesthesiologists else None
        
        assistants = Staff.query.filter(
            Staff.role.in_(['主治医师', '住院医师', '外科医师']),
            Staff.is_active == True
        ).all()
        selected_assistant = assistants[0] if assistants else None
        
        schedule = SurgerySchedule(
            schedule_number=SchedulingService.generate_schedule_number(),
            request_id=surgery_request.id,
            operating_room_id=selected_slot['operating_room_id'],
            anesthesiologist_id=selected_anesthesiologist.id if selected_anesthesiologist else None,
            assistant_id=selected_assistant.id if selected_assistant else surgery_request.surgeon_id,
            scheduled_date=date.fromisoformat(selected_slot['scheduled_date']),
            start_time=datetime.strptime(selected_slot['start_time'], '%H:%M').time(),
            end_time=datetime.strptime(selected_slot['end_time'], '%H:%M').time(),
            estimated_duration=duration,
            transition_time=30,
            status='scheduled'
        )
        
        db.session.add(schedule)
        db.session.commit()
        
        return schedule
    
    @staticmethod
    def create_schedule(data):
        required_fields = ['request_id', 'operating_room_id', 'scheduled_date', 'start_time']
        for field in required_fields:
            if not data.get(field):
                raise ValueError(f'缺少必填字段: {field}')
        
        request = SurgeryRequest.query.get(data['request_id'])
        if not request:
            raise ValueError('手术申请不存在')
        
        if request.status != 'approved':
            raise ValueError('只能排程已审批的手术申请')
        
        if request.schedule:
            raise ValueError('该手术申请已排程')
        
        conflicts = SchedulingService.check_resource_conflicts(data)
        if conflicts:
            raise ValueError(f'存在资源冲突: {", ".join([c["message"] for c in conflicts])}')
        
        schedule = SurgerySchedule(
            schedule_number=SchedulingService.generate_schedule_number(),
            request_id=data['request_id'],
            operating_room_id=data['operating_room_id'],
            anesthesiologist_id=data.get('anesthesiologist_id'),
            assistant_id=data.get('assistant_id'),
            scheduled_date=date.fromisoformat(data['scheduled_date']),
            start_time=SchedulingService.parse_time(data['start_time']),
            end_time=SchedulingService.parse_time(data.get('end_time')),
            estimated_duration=data.get('estimated_duration'),
            transition_time=data.get('transition_time', 30),
            status='scheduled',
            remarks=data.get('remarks')
        )
        
        db.session.add(schedule)
        db.session.commit()
        
        return schedule
    
    @staticmethod
    def update_schedule(schedule, data):
        if schedule.status in ['completed', 'cancelled']:
            raise ValueError('无法修改已完成或已取消的排程')
        
        if schedule.status == 'in_progress':
            allowed_fields = ['actual_duration', 'remarks']
            for field in allowed_fields:
                if field in data:
                    setattr(schedule, field, data[field])
        else:
            check_data = {
                'operating_room_id': data.get('operating_room_id', schedule.operating_room_id),
                'scheduled_date': data.get('scheduled_date', schedule.scheduled_date),
                'start_time': data.get('start_time', schedule.start_time),
                'end_time': data.get('end_time', schedule.end_time),
                'anesthesiologist_id': data.get('anesthesiologist_id', schedule.anesthesiologist_id),
                'assistant_id': data.get('assistant_id', schedule.assistant_id),
                'exclude_schedule_id': schedule.id
            }
            
            conflicts = SchedulingService.check_resource_conflicts(check_data)
            if conflicts:
                raise ValueError(f'存在资源冲突: {", ".join([c["message"] for c in conflicts])}')
            
            for key, value in data.items():
                if hasattr(schedule, key):
                    if key == 'scheduled_date' and isinstance(value, str):
                        value = date.fromisoformat(value)
                    elif key in ['start_time', 'end_time']:
                        value = SchedulingService.parse_time(value)
                    setattr(schedule, key, value)
        
        db.session.commit()
        return schedule
    
    @staticmethod
    def cancel_schedule(schedule):
        if schedule.status in ['completed', 'cancelled']:
            raise ValueError('该排程已完成或已取消')
        
        schedule.status = 'cancelled'
        db.session.commit()
        return schedule
    
    @staticmethod
    def get_daily_view(scheduled_date):
        if isinstance(scheduled_date, str):
            scheduled_date = date.fromisoformat(scheduled_date)
        
        operating_rooms = OperatingRoom.query.filter_by(is_active=True).order_by(OperatingRoom.room_number).all()
        
        schedules = SurgerySchedule.query.filter(
            SurgerySchedule.scheduled_date == scheduled_date,
            SurgerySchedule.status.in_(['scheduled', 'in_progress', 'completed'])
        ).order_by(SurgerySchedule.start_time).all()
        
        room_schedules = {}
        for room in operating_rooms:
            room_schedules[room.id] = {
                'room': room.to_dict(),
                'schedules': []
            }
        
        for schedule in schedules:
            if schedule.operating_room_id in room_schedules:
                schedule_dict = schedule.to_dict()
                if schedule.request:
                    schedule_dict['patient_name'] = schedule.request.patient_name
                    schedule_dict['surgery_type'] = schedule.request.surgery_type
                room_schedules[schedule.operating_room_id]['schedules'].append(schedule_dict)
        
        stats = {
            'total_scheduled': len([s for s in schedules if s.status == 'scheduled']),
            'total_in_progress': len([s for s in schedules if s.status == 'in_progress']),
            'total_completed': len([s for s in schedules if s.status == 'completed']),
            'total_rooms': len(operating_rooms),
            'utilized_rooms': len([r for r in room_schedules.values() if len(r['schedules']) > 0])
        }
        
        return {
            'date': scheduled_date.isoformat(),
            'operating_rooms': list(room_schedules.values()),
            'statistics': stats
        }
