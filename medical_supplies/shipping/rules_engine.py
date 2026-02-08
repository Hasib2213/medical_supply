from shipping.models import ShippingZone, ShippingMethod, ShippingRate
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class ShippingRulesEngine:
    """Calculate shipping based on rules"""
    
    @staticmethod
    def get_shipping_methods(country, state=None, weight=None, order_total=None):
        """Get available shipping methods for location"""
        try:
            # Find matching zone
            zone = ShippingZone.objects.filter(
                countries__contains=country,
                is_active=True
            ).first()
            
            if not zone:
                return []
            
            # Get active methods for zone
            methods = ShippingMethod.objects.filter(
                zone=zone,
                is_active=True
            )
            
            # Filter by criteria
            if order_total is not None:
                methods = [m for m in methods if m.min_order_value is None or order_total >= m.min_order_value]
            
            return methods
        
        except Exception as e:
            logger.error(f"Error getting shipping methods: {str(e)}")
            return []
    
    @staticmethod
    def calculate_shipping_cost(method, weight=None, order_total=None):
        """Calculate shipping cost based on weight/price"""
        try:
            if method.type == 'free':
                return Decimal('0')
            
            elif method.type == 'fixed':
                return method.base_cost
            
            elif method.type == 'weight' and weight:
                rates = ShippingRate.objects.filter(
                    shipping_method=method,
                    min_weight__lte=weight,
                    max_weight__gte=weight
                ).first()
                return rates.cost if rates else method.base_cost
            
            elif method.type == 'price' and order_total:
                rates = ShippingRate.objects.filter(
                    shipping_method=method,
                    min_price__lte=order_total,
                    max_price__gte=order_total
                ).first()
                return rates.cost if rates else method.base_cost
            
            return method.base_cost
        
        except Exception as e:
            logger.error(f"Error calculating shipping cost: {str(e)}")
            return method.base_cost