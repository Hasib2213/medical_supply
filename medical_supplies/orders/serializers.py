from rest_framework import serializers
from orders.models import Order, OrderItem, OrderStatusLog
from accounts.serializers import AddressSerializer
from products.serializers import ProductListSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    """Order item serializer"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)
    product_image = serializers.SerializerMethodField()
    
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'product_sku', 'product_image',
                 'quantity', 'unit_price', 'line_total')
        read_only_fields = ('id', 'line_total')
    
    def get_product_image(self, obj):
        image = obj.product.images.filter(is_primary=True).first()
        if image:
            return image.image.url
        return None


class OrderStatusLogSerializer(serializers.ModelSerializer):
    """Order status log serializer"""
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)
    
    class Meta:
        model = OrderStatusLog
        fields = ('id', 'from_status', 'to_status', 'changed_by_name', 'notes', 'created_at')
        read_only_fields = ('id', 'created_at')


class OrderListSerializer(serializers.ModelSerializer):
    """Order list serializer"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    item_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Order
        fields = ('id', 'order_number', 'status', 'status_display', 'total', 'item_count',
                 'created_at', 'updated_at', 'tracking_number')
        read_only_fields = ('id', 'order_number', 'created_at', 'updated_at')


class OrderDetailSerializer(serializers.ModelSerializer):
    """Order detail serializer"""
    items = OrderItemSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    billing_address = AddressSerializer(read_only=True)
    status_logs = OrderStatusLogSerializer(many=True, read_only=True)
    item_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Order
        fields = ('id', 'order_number', 'status', 'status_display', 'items', 'subtotal',
                 'tax', 'shipping_cost', 'discount_amount', 'total', 'shipping_method',
                 'tracking_number', 'carrier', 'shipping_address', 'billing_address',
                 'customer_notes', 'admin_notes', 'status_logs', 'item_count',
                 'created_at', 'shipped_at', 'delivered_at')
        read_only_fields = ('id', 'order_number', 'created_at', 'shipped_at', 'delivered_at',
                           'status_logs')


class OrderCreateSerializer(serializers.Serializer):
    """Create order serializer"""
    shipping_address_id = serializers.CharField()
    billing_address_id = serializers.CharField()
    shipping_method = serializers.CharField()
    customer_notes = serializers.CharField(required=False, allow_blank=True)


class OrderTrackingSerializer(serializers.ModelSerializer):
    """Order tracking serializer (minimal info)"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Order
        fields = ('order_number', 'status', 'status_display', 'tracking_number', 'carrier',
                 'shipping_method', 'updated_at', 'shipped_at', 'delivered_at')