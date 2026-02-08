from django.db import models
from django.core.validators import MinValueValidator
import uuid

class Cart(models.Model):
    """Shopping cart"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField('accounts.CustomUser', on_delete=models.CASCADE, related_name='cart')
    
    # Pricing calculation
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, 
                                  validators=[MinValueValidator(0)])
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"Cart for {self.user.email}"
    
    def calculate_total(self):
        """Calculate cart total from items"""
        self.subtotal = sum(item.line_total for item in self.items.all())
        self.save()
        return self.subtotal
    
    @property
    def item_count(self):
        """Total items in cart"""
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """Items in shopping cart"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    line_total = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('cart', 'product')
        ordering = ['added_at']
        indexes = [
            models.Index(fields=['cart']),
            models.Index(fields=['product']),
        ]
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Calculate line total before saving"""
        self.line_total = self.quantity * self.product.final_price
        super().save(*args, **kwargs)
        # Update cart total
        self.cart.calculate_total()