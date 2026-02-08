from rest_framework import serializers
from notifications.models import EmailLog

class EmailLogSerializer(serializers.ModelSerializer):
    """Email log serializer"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = EmailLog
        fields = ('id', 'recipient', 'subject', 'email_type', 'status', 'status_display',
                 'sent_at', 'delivered_at', 'opened_at', 'created_at')
        read_only_fields = ('id', 'created_at', 'sent_at', 'delivered_at', 'opened_at')