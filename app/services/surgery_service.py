from datetime import datetime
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
    def create_request(data):
        required_fields = ['patient_name', 'surgery_type']
        for field in required_fields:
            if not data.get(field):
                raise ValueError(f'缺少必填字段: {field}')
        
        request = SurgeryRequest(
            request_number=SurgeryService.generate_request_number(),
            patient_name=data.get('patient_name'),
            patient_id=data.get('patient_id'),
            diagnosis=data.get('diagnosis'),
            surgery_type=data.get('surgery_type'),
            surgery_level=data.get('surgery_level'),
            department=data.get('department'),
            surgeon_id=data.get('surgeon_id'),
            preferred_date=data.get('preferred_date'),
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
