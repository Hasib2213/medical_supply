from django.db import models
import uuid

class EmailLog(models.Model):
    """Email sending log for tracking"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('bounced', 'Bounced'),
        ('failed', 'Failed'),
        ('opened', 'Opened'),
        ('clicked', 'Clicked'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Email info
    recipient = models.EmailField(db_index=True)
    subject = models.CharField(max_length=255)
    email_type = models.CharField(max_length=50, db_index=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Content
    body = models.TextField()
    gateway_message_id = models.CharField(max_length=255, blank=True)
    
    # Relations
    user = models.ForeignKey('accounts.CustomUser', on_delete=models.SET_NULL, null=True, 
                            related_name='email_logs')
    order = models.ForeignKey('orders.Order', on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='email_logs')
    
    # Tracking
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'status']),
            models.Index(fields=['email_type']),
            models.Index(fields=['created_at']),
        ]
        verbose_name_plural = 'Email Logs'
    
    def __str__(self):
        return f"{self.email_type} - {self.recipient} ({self.status})"