from app import db
from app.models.supply_item import SupplyItem

class SupplyService:
    
    @staticmethod
    def check_stock_availability(supplies_needed):
        results = {
            'all_available': True,
            'items': [],
            'alerts': []
        }
        
        for item in supplies_needed:
            item_code = item.get('item_code')
            quantity = item.get('quantity', 1)
            
            if not item_code:
                continue
            
            supply_item = SupplyItem.query.filter_by(item_code=item_code).first()
            
            if not supply_item:
                results['items'].append({
                    'item_code': item_code,
                    'name': item.get('name', '未知'),
                    'requested': quantity,
                    'available': 0,
                    'status': 'not_found'
                })
                results['all_available'] = False
                continue
            
            status = 'available'
            if supply_item.current_stock < quantity:
                status = 'insufficient'
                results['all_available'] = False
            
            if supply_item.current_stock <= supply_item.min_stock:
                results['alerts'].append({
                    'item_code': item_code,
                    'name': supply_item.name,
                    'current_stock': supply_item.current_stock,
                    'min_stock': supply_item.min_stock,
                    'message': '库存低于安全线'
                })
            
            results['items'].append({
                'item_code': item_code,
                'name': supply_item.name,
                'requested': quantity,
                'available': supply_item.current_stock,
                'status': status,
                'unit': supply_item.unit
            })
        
        return results
    
    @staticmethod
    def reserve_supplies(schedule_id, supplies_needed):
        stock_check = SupplyService.check_stock_availability(supplies_needed)
        
        if not stock_check['all_available']:
            insufficient_items = [
                item for item in stock_check['items'] 
                if item['status'] in ['insufficient', 'not_found']
            ]
            return {
                'success': False,
                'message': '部分物料库存不足或不存在',
                'insufficient_items': insufficient_items
            }
        
        for item in supplies_needed:
            item_code = item.get('item_code')
            quantity = item.get('quantity', 1)
            
            if not item_code:
                continue
            
            supply_item = SupplyItem.query.filter_by(item_code=item_code).first()
            if supply_item:
                supply_item.current_stock -= quantity
        
        db.session.commit()
        
        return {
            'success': True,
            'message': '物料预留成功',
            'schedule_id': schedule_id,
            'items_reserved': stock_check['items']
        }
    
    @staticmethod
    def release_reserved_supplies(schedule_id):
        return {
            'success': True,
            'message': '物料预留已释放'
        }
    
    @staticmethod
    def get_low_stock_alerts():
        low_stock_items = SupplyItem.query.filter(
            SupplyItem.current_stock <= SupplyItem.min_stock,
            SupplyItem.is_active == True
        ).all()
        
        alerts = []
        for item in low_stock_items:
            alerts.append({
                'item_code': item.item_code,
                'name': item.name,
                'category': item.category,
                'current_stock': item.current_stock,
                'min_stock': item.min_stock,
                'unit': item.unit,
                'location': item.location,
                'supplier': item.supplier,
                'severity': 'critical' if item.current_stock == 0 else 'warning'
            })
        
        return alerts
    
    @staticmethod
    def update_stock(item_code, quantity, operation='add'):
        supply_item = SupplyItem.query.filter_by(item_code=item_code).first()
        
        if not supply_item:
            raise ValueError(f'物料不存在: {item_code}')
        
        if operation == 'add':
            supply_item.current_stock += quantity
        elif operation == 'subtract':
            if supply_item.current_stock < quantity:
                raise ValueError('库存不足')
            supply_item.current_stock -= quantity
        else:
            raise ValueError('无效的操作类型')
        
        db.session.commit()
        
        return supply_item.to_dict()
