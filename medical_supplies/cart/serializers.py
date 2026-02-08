from rest_framework import serializers
from cart.models import Cart, CartItem
from products.serializers import ProductListSerializer

class CartItemSerializer(serializers.ModelSerializer):
    """Cart item serializer"""
    product_detail = ProductListSerializer(source='product', read_only=True)
    product_id = serializers.CharField(write_only=True)
    
    class Meta:
        model = CartItem
        fields = ('id', 'product', 'product_id', 'product_detail', 'quantity', 'line_total', 'added_at')
        read_only_fields = ('id', 'line_total', 'added_at')
    
    def create(self, validated_data):
        product_id = validated_data.pop('product_id')
        validated_data['product_id'] = product_id
        return super().create(validated_data)


class CartSerializer(serializers.ModelSerializer):
    """Cart serializer"""
    items = CartItemSerializer(many=True, read_only=True)
    item_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Cart
        fields = ('id', 'items', 'subtotal', 'item_count', 'updated_at')
        read_only_fields = ('id', 'subtotal', 'item_count', 'updated_at')


class AddToCartSerializer(serializers.Serializer):
    """Add to cart serializer"""
    product_id = serializers.CharField()
    quantity = serializers.IntegerField(min_value=1, default=1)