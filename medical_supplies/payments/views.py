from rest_framework import viewsets, status, permissions, views
from rest_framework.decorators import action
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import stripe
from django.conf import settings
from payments.models import Payment, PaymentMethodToken
from payments.serializers import PaymentSerializer, PaymentMethodTokenSerializer, ProcessPaymentSerializer
from payments.stripe_handler import StripePaymentHandler
from orders.models import Order
from django.utils import timezone

stripe.api_key = settings.STRIPE_SECRET_KEY

class PaymentViewSet(viewsets.ViewSet):
    """Payment processing"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def create_payment_intent(self, request):
        """Create Stripe payment intent"""
        try:
            order_id = request.data.get('order_id')
            order = Order.objects.get(id=order_id, user=request.user)
            
            intent = StripePaymentHandler.create_payment_intent(order)
            return Response({
                'client_secret': intent.client_secret,
                'amount': int(order.total * 100),
                'currency': 'usd'
            })
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def confirm_payment(self, request):
        """Confirm Stripe payment"""
        try:
            payment_intent_id = request.data.get('payment_intent_id')
            order_id = request.data.get('order_id')
            
            order = Order.objects.get(id=order_id, user=request.user)
            result = StripePaymentHandler.confirm_payment(payment_intent_id)
            
            if result['success']:
                # Create payment record
                intent = result['intent']
                payment = Payment.objects.create(
                    order=order,
                    gateway='stripe',
                    transaction_id=intent.id,
                    amount=order.total,
                    status='succeeded',
                    raw_response=intent.to_dict_recursive(),
                    processed_at=timezone.now()
                )
                
                # Update order status
                order.status = 'processing'
                order.payment = payment
                order.save()
                
                return Response({'success': True, 'message': 'Payment successful'})
            else:
                return Response({'success': False, 'error': result['error']},
                              status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def payment_methods(self, request):
        """Get user's saved payment methods"""
        methods = PaymentMethodToken.objects.filter(user=request.user, is_active=True)
        serializer = PaymentMethodTokenSerializer(methods, many=True)
        return Response(serializer.data)


class PaymentWebhookView(views.APIView):
    """Handle Stripe webhooks"""
    permission_classes = [permissions.AllowAny]
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """Process Stripe webhook"""
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        
        try:
            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return Response({'error': 'Invalid payload'}, status=status.HTTP_400_BAD_REQUEST)
        except stripe.error.SignatureVerificationError:
            return Response({'error': 'Invalid signature'}, status=status.HTTP_400_BAD_REQUEST)
        
        StripePaymentHandler.handle_webhook(event)
        return Response({'status': 'success'})