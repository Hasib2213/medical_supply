"""Custom throttling for API rate limiting"""
from rest_framework.throttling import SimpleRateThrottle

class AnonRateThrottle(SimpleRateThrottle):
    """Throttle for anonymous users"""
    scope = 'anon'
    
    def get_ident(self, request):
        return request.META.get('REMOTE_ADDR', '')


class UserRateThrottle(SimpleRateThrottle):
    """Throttle for authenticated users"""
    scope = 'user'
    
    def get_ident(self, request):
        return request.user.id if request.user else request.META.get('REMOTE_ADDR', '')


class PaymentRateThrottle(SimpleRateThrottle):
    """Strict throttle for payment endpoints"""
    scope = 'payment'
    
    def get_ident(self, request):
        return request.user.id if request.user else request.META.get('REMOTE_ADDR', '')


class LoginRateThrottle(SimpleRateThrottle):
    """Throttle for login endpoint"""
    scope = 'login'
    
    def get_ident(self, request):
        return request.POST.get('email', request.META.get('REMOTE_ADDR', ''))