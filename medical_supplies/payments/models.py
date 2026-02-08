from django.db import models
from django.core.validators import MinValueValidator
import uuid

class Payment(models.Model):
    """Payment transactions"""
    
    GATEWAY_CHOICES = [
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
        ('local', 'Local Gateway'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.OneToOneField('orders.Order', on_delete=models.PROTECT, related_name='payment_record')
    
    # Payment details
    gateway = models.CharField(max_length=20, choices=GATEWAY_CHOICES)
    transaction_id = models.CharField(max_length=255, unique=True, db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='USD')
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', db_index=True)
    
    # Raw gateway response
    raw_response = models.JSONField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    # Card info (PCI compliant - only last 4 digits)
    card_last_four = models.CharField(max_length=4, blank=True)
    card_brand = models.CharField(max_length=50, blank=True)
    cardholder_name = models.CharField(max_length=255, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['transaction_id']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
        verbose_name_plural = 'Payments'
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.status}"


class PaymentMethodToken(models.Model):
    """Tokenized payment methods (PCI compliant)"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE, related_name='payment_methods')
    
    gateway = models.CharField(max_length=20, choices=Payment.GATEWAY_CHOICES)
    gateway_token = models.CharField(max_length=255, unique=True, db_index=True)
    
    card_last_four = models.CharField(max_length=4)
    card_brand = models.CharField(max_length=50)
    expiry_month = models.PositiveIntegerField()
    expiry_year = models.PositiveIntegerField()
    cardholder_name = models.CharField(max_length=255)
    
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_default', '-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['gateway_token']),
        ]
        verbose_name_plural = 'Payment Method Tokens'
    
    def __str__(self):
        return f"{self.cardholder_name} - {self.card_brand} ****{self.card_last_four}"