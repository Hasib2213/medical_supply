from django.core.mail import send_mail
from django.template.loader import render_to_string
from notifications.models import EmailLog
import logging

logger = logging.getLogger(__name__)

class EmailService:
    """Service for sending emails"""
    
    @staticmethod
    def send_email(recipient, subject, template_name, context, email_type='general', user=None, order=None):
        """Send email with template"""
        try:
            html_message = render_to_string(f'emails/{template_name}', context)
            
            send_mail(
                subject,
                '',  # Plain text body
                'noreply@medicalsupplies.com',
                [recipient],
                html_message=html_message,
                fail_silently=False,
            )
            
            # Log email
            EmailLog.objects.create(
                recipient=recipient,
                subject=subject,
                email_type=email_type,
                body=html_message,
                user=user,
                order=order,
                status='sent'
            )
            
            logger.info(f"Email sent to {recipient} - {email_type}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to send email to {recipient}: {str(e)}")
            EmailLog.objects.create(
                recipient=recipient,
                subject=subject,
                email_type=email_type,
                body='',
                user=user,
                order=order,
                status='failed',
                error_message=str(e)
            )
            return False