from django.db import models
from django.core.validators import MinValueValidator
import uuid

class ShippingZone(models.Model):
    """Define shipping zones"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, db_index=True)
    description = models.TextField(blank=True)
    countries = models.JSONField(default=list, help_text="List of country codes")
    states = models.JSONField(default=list, help_text="List of state/province codes")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['is_active']),
        ]
        verbose_name_plural = 'Shipping Zones'
    
    def __str__(self):
        return self.name


class ShippingMethod(models.Model):
    """Shipping method configurations"""
    
    TYPE_CHOICES = [
        ('free', 'Free'),
        ('fixed', 'Fixed Rate'),
        ('weight', 'Weight-based'),
        ('price', 'Price-based'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    zone = models.ForeignKey(ShippingZone, on_delete=models.CASCADE, related_name='methods')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    
    # Pricing
    base_cost = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                   default=0)
    min_order_value = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                         null=True, blank=True)
    
    # Weight-based
    weight_unit = models.CharField(max_length=10, default='kg')
    weight_threshold = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True, db_index=True)
    
    # Delivery estimates
    min_delivery_days = models.PositiveIntegerField(default=1)
    max_delivery_days = models.PositiveIntegerField(default=7)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['zone', 'name']
        indexes = [
            models.Index(fields=['zone', 'is_active']),
        ]
        verbose_name_plural = 'Shipping Methods'
    
    def __str__(self):
        return f"{self.zone.name} - {self.name}"


class ShippingRate(models.Model):
    """Weight or price based shipping rates"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipping_method = models.ForeignKey(ShippingMethod, on_delete=models.CASCADE, related_name='rates')
    
    # Range
    min_weight = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                    null=True, blank=True)
    max_weight = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                    null=True, blank=True)
    min_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                   null=True, blank=True)
    max_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], 
                                   null=True, blank=True)
    
    # Cost
    cost = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    
    class Meta:
        ordering = ['shipping_method', 'min_weight', 'min_price']
        verbose_name_plural = 'Shipping Rates'
    
    def __str__(self):
        return f"{self.shipping_method.name} - {self.min_weight}kg to {self.max_weight}kg"