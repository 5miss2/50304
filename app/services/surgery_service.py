from datetime import datetime, date
from app import db
from app.models.surgery_request import SurgeryRequest

class SurgeryService:
    
    @staticmethod
    def generate_request_number():
        today = datetime.now().strftime('%Y%m%d')
        count = SurgeryRequest.query.filter(
            SurgeryRequest.request_number.like(f'SR{today}%')
        ).count()
        return f'SR{today}{count + 1:04d}'
    
    @staticmethod
    def _parse_date(date_val):
        if date_val is None:
            return None
        if isinstance(date_val, date):
            return date_val
        if isinstance(date_val, str):
            try:
                return date.fromisoformat(date_val)
            except ValueError:
                raise ValueError(f'无效的日期格式: {date_val}')
        raise ValueError(f'不支持的日期类型: {type(date_val)}')
    
    @staticmethod
    def create_request(data):
        required_fields = ['patient_name', 'surgery_type']
        for field in required_fields:
            if not data.get(field):
                raise ValueError(f'缺少必填字段: {field}')
        
        preferred_date = SurgeryService._parse_date(data.get('preferred_date'))
        
        request = SurgeryRequest(
            request_number=SurgeryService.generate_request_number(),
            patient_name=data.get('patient_name'),
            patient_id=data.get('patient_id'),
            diagnosis=data.get('diagnosis'),
            surgery_type=data.get('surgery_type'),
            surgery_level=data.get('surgery_level'),
            department=data.get('department'),
            surgeon_id=data.get('surgeon_id'),
            preferred_date=preferred_date,
            urgency=data.get('urgency', 'normal'),
            estimated_duration=data.get('estimated_duration'),
            special_requirements=data.get('special_requirements'),
            equipment_needed=data.get('equipment_needed'),
            supplies_needed=data.get('supplies_needed'),
            status='pending'
        )
        
        db.session.add(request)
        db.session.commit()
        
        return request
    
    @staticmethod
    def update_request(request, data):
        if request.status not in ['pending', 'rejected']:
            raise ValueError('只能修改待审批或已拒绝的申请')
        
        allowed_fields = [
            'patient_name', 'patient_id', 'diagnosis', 'surgery_type',
            'surgery_level', 'department', 'surgeon_id', 'preferred_date',
            'urgency', 'estimated_duration', 'special_requirements',
            'equipment_needed', 'supplies_needed'
        ]
        
        for field in allowed_fields:
            if field in data:
                if field == 'preferred_date':
                    setattr(request, field, SurgeryService._parse_date(data[field]))
                else:
                    setattr(request, field, data[field])
        
        if request.status == 'rejected':
            request.status = 'pending'
            request.rejection_reason = None
        
        db.session.commit()
        return request
    
    @staticmethod
    def approve_request(request):
        if request.status != 'pending':
            raise ValueError('只能审批待审批的申请')
        
        request.status = 'approved'
        db.session.commit()
        return request
    
    @staticmethod
    def reject_request(request, reason):
        if request.status != 'pending':
            raise ValueError('只能拒绝待审批的申请')
        
        if not reason:
            raise ValueError('拒绝原因不能为空')
        
        request.status = 'rejected'
        request.rejection_reason = reason
        db.session.commit()
        return request
