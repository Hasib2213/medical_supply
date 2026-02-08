from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from cart.models import Cart, CartItem
from products.models import Product
from cart.serializers import CartSerializer, CartItemSerializer, AddToCartSerializer

class CartViewSet(viewsets.ViewSet):
    """Shopping cart management"""
    permission_classes = [permissions.IsAuthenticated]
    
    def list(self, request):
        """Get user's cart"""
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)
    
    @transaction.atomic
    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """Add item to cart"""
        serializer = AddToCartSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            product = Product.objects.get(id=serializer.validated_data['product_id'])
            cart, _ = Cart.objects.get_or_create(user=request.user)
            
            # Check inventory
            if hasattr(product, 'inventory'):
                if product.inventory.quantity_on_hand < serializer.validated_data['quantity']:
                    return Response({'error': 'Insufficient stock'},
                                  status=status.HTTP_400_BAD_REQUEST)
            
            # Add or update cart item
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': serializer.validated_data['quantity']}
            )
            
            if not created:
                cart_item.quantity += serializer.validated_data['quantity']
                cart_item.save()
            
            cart.calculate_total()
            response_serializer = CartSerializer(cart)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['put'])
    def update_item(self, request):
        """Update cart item quantity"""
        try:
            cart = request.user.cart
            product_id = request.data.get('product_id')
            quantity = request.data.get('quantity', 1)
            
            cart_item = CartItem.objects.get(cart=cart, product_id=product_id)
            
            if quantity <= 0:
                cart_item.delete()
            else:
                cart_item.quantity = quantity
                cart_item.save()
            
            cart.calculate_total()
            serializer = CartSerializer(cart)
            return Response(serializer.data)
        
        except CartItem.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['delete'])
    def remove_item(self, request):
        """Remove item from cart"""
        try:
            cart = request.user.cart
            product_id = request.data.get('product_id')
            
            CartItem.objects.filter(cart=cart, product_id=product_id).delete()
            cart.calculate_total()
            
            serializer = CartSerializer(cart)
            return Response(serializer.data)
        
        except CartItem.DoesNotExist:
            return Response({'error': 'Cart item not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        """Clear entire cart"""
        cart = request.user.cart
        cart.items.all().delete()
        cart.subtotal = 0
        cart.save()
        
        serializer = CartSerializer(cart)
        return Response(serializer.data)