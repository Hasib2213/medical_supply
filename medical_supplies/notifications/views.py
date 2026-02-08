from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from notifications.models import EmailLog
from notifications.serializers import EmailLogSerializer
from notifications.email_service import EmailService
import logging

logger = logging.getLogger(__name__)

class EmailLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Email log tracking (read-only)"""
    serializer_class = EmailLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get email logs for current user"""
        return EmailLog.objects.filter(user=self.request.user).order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get emails by type"""
        email_type = request.query_params.get('type')
        if not email_type:
            return Response({'error': 'Type parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(email_type=email_type)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_status(self, request):
        """Get emails by status"""
        status_param = request.query_params.get('status')
        if not status_param:
            return Response({'error': 'Status parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(status=status_param)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_order(self, request):
        """Get emails for specific order"""
        order_id = request.query_params.get('order_id')
        if not order_id:
            return Response({'error': 'Order ID parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(order_id=order_id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get email statistics"""
        queryset = self.get_queryset()
        
        stats = {
            'total': queryset.count(),
            'sent': queryset.filter(status='sent').count(),
            'delivered': queryset.filter(status='delivered').count(),
            'failed': queryset.filter(status='failed').count(),
            'bounced': queryset.filter(status='bounced').count(),
            'by_type': {}
        }
        
        # Count by email type
        email_types = queryset.values('email_type').distinct()
        for item in email_types:
            email_type = item['email_type']
            stats['by_type'][email_type] = queryset.filter(email_type=email_type).count()
        
        return Response(stats)


class ContactMessageView(viewsets.ViewSet):
    """Handle contact form submissions"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def submit(self, request):
        """Submit contact message"""
        try:
            name = request.data.get('name')
            email = request.data.get('email')
            subject = request.data.get('subject')
            message = request.data.get('message')
            
            # Validate required fields
            if not all([name, email, subject, message]):
                return Response(
                    {'error': 'All fields (name, email, subject, message) are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Send contact email to admin
            context = {
                'name': name,
                'email': email,
                'subject': subject,
                'message': message,
            }
            
            EmailService.send_email(
                recipient='support@medicalsupplies.com',
                subject=f'New Contact Message: {subject}',
                template_name='contact_message.html',
                context=context,
                email_type='contact_message'
            )
            
            # Send confirmation to customer
            EmailService.send_email(
                recipient=email,
                subject='We received your message',
                template_name='contact_confirmation.html',
                context={'name': name},
                email_type='contact_confirmation'
            )
            
            logger.info(f"Contact message received from {email}")
            return Response({
                'message': 'Your message has been sent successfully. We will get back to you soon.'
            }, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            logger.error(f"Error submitting contact message: {str(e)}")
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)