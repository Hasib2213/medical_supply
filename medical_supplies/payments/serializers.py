from rest_framework import serializers
from payments.models import Payment, PaymentMethodToken

class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    gateway_display = serializers.CharField(source='get_gateway_display', read_only=True)
    
    class Meta:
        model = Payment
        fields = ('id', 'order', 'gateway', 'gateway_display', 'amount', 'currency',
                 'status', 'status_display', 'card_last_four', 'card_brand',
                 'cardholder_name', 'created_at', 'processed_at')
        read_only_fields = ('id', 'created_at', 'processed_at')


class PaymentMethodTokenSerializer(serializers.ModelSerializer):
    """Payment method token serializer"""
    
    class Meta:
        model = PaymentMethodToken
        fields = ('id', 'card_last_four', 'card_brand', 'cardholder_name',
                 'expiry_month', 'expiry_year', 'is_default', 'gateway', 'created_at')
        read_only_fields = ('id', 'created_at')


class ProcessPaymentSerializer(serializers.Serializer):
    """Process payment serializer"""
    payment_method = serializers.CharField(help_text="stripe_token or payment_method_id")
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    currency = serializers.CharField(default='USD', max_length=3)
    description = serializers.CharField(required=False)