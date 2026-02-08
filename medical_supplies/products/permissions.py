"""Custom permissions for products"""
from rest_framework import permissions

class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow admins to edit products.
    """
    
    def has_permission(self, request, view):
        # Allow GET, HEAD, OPTIONS requests
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For write operations, user must be admin
        return request.user and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        # Allow GET, HEAD, OPTIONS requests
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For write operations, user must be admin
        return request.user and request.user.is_staff


class CanCreateReview(permissions.BasePermission):
    """
    Permission to allow users to create reviews only if they've purchased the product
    """
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Only authenticated users can create reviews
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Check if user has purchased this product
        from orders.models import OrderItem
        return OrderItem.objects.filter(
            product=obj,
            order__user=request.user,
            order__status='delivered'
        ).exists()