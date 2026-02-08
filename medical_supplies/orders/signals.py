"""Django signals for order operations"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from orders.models import Order, OrderStatusLog
from notifications.tasks import send_order_status_update
from products.utils import InventoryUtils
import logging

logger = logging.getLogger(__name__)

@receiver(pre_save, sender=Order)
def order_pre_save(sender, instance, **kwargs):
    """Before order is saved"""
    try:
        # Check if status is changing
        if instance.pk:
            old_order = Order.objects.get(pk=instance.pk)
            if old_order.status != instance.status:
                # Status is changing - will handle in post_save
                instance._status_changed = True
                instance._old_status = old_order.status
    except Order.DoesNotExist:
        pass


@receiver(post_save, sender=Order)
def order_post_save(sender, instance, created, **kwargs):
    """After order is saved"""
    try:
        if created:
            logger.info(f"New order created: {instance.order_number}")
            # Send confirmation email (handled by view)
        
        # Handle status change
        if hasattr(instance, '_status_changed') and instance._status_changed:
            old_status = instance._old_status
            new_status = instance.status
            
            # Create status log
            OrderStatusLog.objects.create(
                order=instance,
                from_status=old_status,
                to_status=new_status,
                notes=f'Status changed from {old_status} to {new_status}'
            )
            
            # Send notification email (async)
            send_order_status_update.delay(str(instance.id), new_status)
            
            logger.info(f"Order {instance.order_number} status changed: {old_status} → {new_status}")
    
    except Exception as e:
        logger.error(f"Error in order post_save signal: {str(e)}")


@receiver(post_save, sender=Order)
def handle_order_status_shipped(sender, instance, **kwargs):
    """Handle when order status becomes 'shipped'"""
    if instance.status == 'shipped':
        logger.info(f"Order {instance.order_number} marked as shipped")
        # Can add additional logic here


@receiver(post_save, sender=Order)
def handle_order_status_delivered(sender, instance, **kwargs):
    """Handle when order status becomes 'delivered'"""
    if instance.status == 'delivered':
        # Confirm inventory
        for item in instance.items.all():
            InventoryUtils.confirm_inventory(item.product, item.quantity)
        
        logger.info(f"Order {instance.order_number} delivered - inventory confirmed")
        # Send delivery notification


@receiver(post_save, sender=Order)
def handle_order_status_cancelled(sender, instance, **kwargs):
    """Handle when order is cancelled"""
    if instance.status == 'cancelled':
        # Release reserved inventory
        for item in instance.items.all():
            InventoryUtils.release_inventory(item.product, item.quantity)
        
        logger.info(f"Order {instance.order_number} cancelled - inventory released")