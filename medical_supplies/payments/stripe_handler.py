import stripe
import logging
from django.conf import settings
from orders.models import Order
from payments.models import Payment
from django.utils import timezone

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_SECRET_KEY

class StripePaymentHandler:
    """Handle Stripe payment processing"""
    
    @staticmethod
    def create_payment_intent(order):
        """Create Stripe payment intent"""
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(order.total * 100),  # Convert to cents
                currency='usd',
                metadata={
                    'order_id': str(order.id),
                    'order_number': order.order_number,
                    'customer_email': order.user.email,
                }
            )
            logger.info(f"Payment intent created for order {order.order_number}")
            return intent
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating payment intent: {str(e)}")
            raise
    
    @staticmethod
    def confirm_payment(payment_intent_id):
        """Confirm Stripe payment"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            if intent.status == 'succeeded':
                return {
                    'success': True,
                    'intent': intent,
                }
            else:
                return {
                    'success': False,
                    'error': f'Payment status: {intent.status}',
                }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error confirming payment: {str(e)}")
            return {
                'success': False,
                'error': str(e),
            }
    
    @staticmethod
    def handle_webhook(event):
        """Handle Stripe webhook events"""
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            order_id = payment_intent['metadata'].get('order_id')
            
            try:
                order = Order.objects.get(id=order_id)
                
                # Create or update payment
                payment, created = Payment.objects.update_or_create(
                    transaction_id=payment_intent['id'],
                    defaults={
                        'order': order,
                        'gateway': 'stripe',
                        'amount': order.total,
                        'status': 'succeeded',
                        'raw_response': payment_intent,
                        'processed_at': timezone.now(),
                        'card_last_four': payment_intent['charges']['data'][0]['payment_method_details']['card']['last4'] if payment_intent['charges']['data'] else '',
                        'card_brand': payment_intent['charges']['data'][0]['payment_method_details']['card']['brand'] if payment_intent['charges']['data'] else '',
                    }
                )
                
                # Update order status
                order.status = 'processing'
                order.payment = payment
                order.save()
                
                # Send confirmation email
                from notifications.tasks import send_order_confirmation
                send_order_confirmation.delay(str(order.id))
                
                logger.info(f"Payment succeeded for order {order.order_number}")
            
            except Order.DoesNotExist:
                logger.error(f"Order not found for payment intent {payment_intent['id']}")
        
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            order_id = payment_intent['metadata'].get('order_id')
            
            try:
                order = Order.objects.get(id=order_id)
                Payment.objects.update_or_create(
                    transaction_id=payment_intent['id'],
                    defaults={
                        'order': order,
                        'gateway': 'stripe',
                        'amount': order.total,
                        'status': 'failed',
                        'error_message': payment_intent.get('last_payment_error', {}).get('message', ''),
                        'raw_response': payment_intent,
                    }
                )
                logger.warning(f"Payment failed for order {order.order_number}")
            except Order.DoesNotExist:
                logger.error(f"Order not found for failed payment {payment_intent['id']}")