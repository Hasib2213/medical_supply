from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.utils import timezone
from orders.models import Order, OrderItem, OrderStatusLog
from orders.serializers import (
    OrderListSerializer,
    OrderDetailSerializer,
    OrderCreateSerializer,
    OrderTrackingSerializer,
    OrderStatusLogSerializer
)
from cart.models import Cart
from shipping.models import ShippingMethod
from products.models import Product
from accounts.models import Address
import uuid

class OrderViewSet(viewsets.ViewSet):
    """Order management"""
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'order_number'
    
    def list(self, request):
        """List user orders"""
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        serializer = OrderListSerializer(orders, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, order_number=None):
        """Get order details"""
        try:
            order = Order.objects.get(order_number=order_number, user=request.user)
            serializer = OrderDetailSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'], url_path='track/(?P<order_number>[^/.]+)')
    def track(self, request, order_number=None):
        """Track order"""
        try:
            order = Order.objects.get(order_number=order_number)
            serializer = OrderTrackingSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @transaction.atomic
    @action(detail=False, methods=['post'])
    def create_order(self, request):
        """Create new order from cart"""
        serializer = OrderCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart = request.user.cart
            if not cart.items.exists():
                return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Get addresses
            shipping_addr = Address.objects.get(
                id=serializer.validated_data['shipping_address_id'],
                user=request.user
            )
            billing_addr = Address.objects.get(
                id=serializer.validated_data['billing_address_id'],
                user=request.user
            )
            
            # Get shipping method
            shipping_method = ShippingMethod.objects.get(
                name=serializer.validated_data['shipping_method']
            )
            
            # Create order
            order = Order.objects.create(
                order_number=self.generate_order_number(),
                user=request.user,
                shipping_address=shipping_addr,
                billing_address=billing_addr,
                shipping_method=shipping_method.name,
                customer_notes=serializer.validated_data.get('customer_notes', ''),
                subtotal=0,
                total=0,
                shipping_cost=shipping_method.base_cost
            )
            
            # Create order items from cart
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    unit_price=cart_item.product.final_price
                )
            
            # Calculate totals
            order.calculate_total()
            order.save()
            
            # Create status log
            OrderStatusLog.objects.create(
                order=order,
                from_status='new',
                to_status='pending',
                notes='Order created'
            )
            
            # Clear cart
            cart.items.all().delete()
            
            # Send confirmation email (Celery task)
            from notifications.tasks import send_order_confirmation
            send_order_confirmation.delay(str(order.id))
            
            response_serializer = OrderDetailSerializer(order)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)
        
        except (Address.DoesNotExist, ShippingMethod.DoesNotExist) as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel_order(self, request, order_number=None):
        """Cancel order"""
        try:
            order = Order.objects.get(order_number=order_number, user=request.user)
            
            if order.status in ['shipped', 'delivered']:
                return Response({'error': 'Cannot cancel shipped/delivered orders'},
                              status=status.HTTP_400_BAD_REQUEST)
            
            old_status = order.status
            order.status = 'cancelled'
            order.cancelled_at = timezone.now()
            order.save()
            
            # Log status change
            OrderStatusLog.objects.create(
                order=order,
                from_status=old_status,
                to_status='cancelled',
                changed_by=request.user,
                notes='Cancelled by customer'
            )
            
            serializer = OrderDetailSerializer(order)
            return Response(serializer.data)
        
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @staticmethod
    def generate_order_number():
        """Generate unique order number"""
        return f"ORD-{uuid.uuid4().hex[:8].upper()}"