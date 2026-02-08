from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from shipping.models import ShippingZone, ShippingMethod, ShippingRate
from shipping.serializers import ShippingZoneSerializer, ShippingMethodSerializer, CalculateShippingSerializer
from shipping.rules_engine import ShippingRulesEngine
import logging

logger = logging.getLogger(__name__)

class ShippingZoneViewSet(viewsets.ReadOnlyModelViewSet):
    """Shipping zone management (read-only for customers)"""
    queryset = ShippingZone.objects.filter(is_active=True)
    serializer_class = ShippingZoneSerializer
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['get'])
    def by_country(self, request):
        """Get shipping zones by country"""
        country = request.query_params.get('country')
        if not country:
            return Response({'error': 'Country parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            zones = ShippingZone.objects.filter(
                countries__contains=country,
                is_active=True
            )
            serializer = self.get_serializer(zones, many=True)
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error getting shipping zones: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ShippingMethodViewSet(viewsets.ReadOnlyModelViewSet):
    """Shipping method management"""
    queryset = ShippingMethod.objects.filter(is_active=True).select_related('zone')
    serializer_class = ShippingMethodSerializer
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """Calculate shipping cost"""
        serializer = CalculateShippingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            data = serializer.validated_data
            methods = ShippingRulesEngine.get_shipping_methods(
                country=data.get('country'),
                state=data.get('state'),
                weight=data.get('weight'),
                order_total=data.get('order_total')
            )
            
            results = []
            for method in methods:
                cost = ShippingRulesEngine.calculate_shipping_cost(
                    method,
                    weight=data.get('weight'),
                    order_total=data.get('order_total')
                )
                results.append({
                    'id': str(method.id),
                    'name': method.name,
                    'description': method.description,
                    'cost': float(cost),
                    'min_delivery_days': method.min_delivery_days,
                    'max_delivery_days': method.max_delivery_days,
                })
            
            return Response({'methods': results})
        
        except Exception as e:
            logger.error(f"Error calculating shipping: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available shipping methods for location"""
        country = request.query_params.get('country')
        if not country:
            return Response({'error': 'Country parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            methods = ShippingRulesEngine.get_shipping_methods(country=country)
            serializer = self.get_serializer(methods, many=True)
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error getting shipping methods: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)