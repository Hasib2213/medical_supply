from rest_framework import serializers
from shipping.models import ShippingZone, ShippingMethod, ShippingRate

class ShippingRateSerializer(serializers.ModelSerializer):
    """Shipping rate serializer"""
    
    class Meta:
        model = ShippingRate
        fields = ('id', 'min_weight', 'max_weight', 'min_price', 'max_price', 'cost')


class ShippingMethodSerializer(serializers.ModelSerializer):
    """Shipping method serializer"""
    rates = ShippingRateSerializer(many=True, read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = ShippingMethod
        fields = ('id', 'name', 'type', 'type_display', 'description', 'base_cost',
                 'min_order_value', 'min_delivery_days', 'max_delivery_days',
                 'is_active', 'rates')


class ShippingZoneSerializer(serializers.ModelSerializer):
    """Shipping zone serializer"""
    methods = ShippingMethodSerializer(many=True, read_only=True)
    
    class Meta:
        model = ShippingZone
        fields = ('id', 'name', 'description', 'countries', 'states', 'is_active', 'methods')


class CalculateShippingSerializer(serializers.Serializer):
    """Calculate shipping serializer"""
    country = serializers.CharField()
    state = serializers.CharField(required=False)
    weight = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    order_total = serializers.DecimalField(max_digits=12, decimal_places=2)