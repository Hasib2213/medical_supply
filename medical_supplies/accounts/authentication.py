"""Custom authentication classes"""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
from accounts.models import UserAuditLog
import logging

logger = logging.getLogger(__name__)

class CustomJWTAuthentication(JWTAuthentication):
    """Custom JWT authentication with logging"""
    
    def authenticate(self, request):
        result = super().authenticate(request)
        
        if result is not None:
            user, validated_token = result
            
            # Log the authentication
            try:
                UserAuditLog.objects.create(
                    user=user,
                    action='login',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    is_success=True
                )
            except Exception as e:
                logger.warning(f"Failed to log authentication: {str(e)}")
        
        return result
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip