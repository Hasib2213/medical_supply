"""Utility functions for products app"""
from django.db.models import Q, Avg, Count
from products.models import Product, ProductReview
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class ProductUtils:
    """Utility functions for product operations"""
    
    @staticmethod
    def get_product_rating(product):
        """Get average rating for product"""
        reviews = ProductReview.objects.filter(product=product, is_approved=True)
        if not reviews.exists():
            return 0
        return reviews.aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0
    
    @staticmethod
    def get_product_reviews_count(product):
        """Get count of approved reviews"""
        return ProductReview.objects.filter(product=product, is_approved=True).count()
    
    @staticmethod
    def get_featured_products(limit=6):
        """Get featured products"""
        return Product.objects.filter(
            is_active=True,
            is_featured=True
        ).select_related('category', 'brand').prefetch_related('images')[:limit]
    
    @staticmethod
    def get_sale_products(limit=None):
        """Get products on sale"""
        queryset = Product.objects.filter(
            is_active=True
        ).filter(
            Q(discount_percentage__isnull=False) | Q(discount_price__isnull=False)
        ).select_related('category', 'brand').prefetch_related('images')
        
        if limit:
            return queryset[:limit]
        return queryset
    
    @staticmethod
    def get_low_stock_products(threshold=10):
        """Get products with low stock"""
        from products.models import ProductInventory
        return ProductInventory.objects.filter(
            quantity_on_hand__lte=threshold
        ).select_related('product')
    
    @staticmethod
    def search_products(query, limit=50):
        """Search products by query"""
        return Product.objects.filter(
            Q(name__icontains=query) |
            Q(sku__icontains=query) |
            Q(description__icontains=query) |
            Q(brand__name__icontains=query)
        ).filter(is_active=True).select_related('category', 'brand').prefetch_related('images')[:limit]
    
    @staticmethod
    def get_category_products(category_slug, limit=None):
        """Get products in category"""
        from products.models import Category
        try:
            category = Category.objects.get(slug=category_slug, is_active=True)
            queryset = Product.objects.filter(
                category=category,
                is_active=True
            ).select_related('category', 'brand').prefetch_related('images')
            
            if limit:
                return queryset[:limit]
            return queryset
        except Category.DoesNotExist:
            return Product.objects.none()
    
    @staticmethod
    def get_brand_products(brand_slug, limit=None):
        """Get products by brand"""
        from products.models import Brand
        try:
            brand = Brand.objects.get(slug=brand_slug, is_active=True)
            queryset = Product.objects.filter(
                brand=brand,
                is_active=True
            ).select_related('category', 'brand').prefetch_related('images')
            
            if limit:
                return queryset[:limit]
            return queryset
        except Brand.DoesNotExist:
            return Product.objects.none()
    
    @staticmethod
    def calculate_product_discount(product):
        """Calculate discount for product"""
        if not product.has_discount:
            return {
                'original_price': float(product.price),
                'final_price': float(product.price),
                'discount_amount': 0,
                'discount_percentage': 0,
            }
        
        return {
            'original_price': float(product.price),
            'final_price': product.final_price,
            'discount_amount': product.discount_amount,
            'discount_percentage': product.discount_percentage or
                                 round((product.discount_amount / product.price * 100), 2),
        }


class InventoryUtils:
    """Utility functions for inventory operations"""
    
    @staticmethod
    def check_availability(product, quantity):
        """Check if product is available in requested quantity"""
        if not hasattr(product, 'inventory'):
            return False
        return product.inventory.quantity_on_hand >= quantity
    
    @staticmethod
    def reserve_inventory(product, quantity):
        """Reserve inventory for order"""
        if not hasattr(product, 'inventory'):
            return False
        
        inventory = product.inventory
        if inventory.quantity_on_hand >= quantity:
            inventory.quantity_reserved += quantity
            inventory.save()
            return True
        return False
    
    @staticmethod
    def release_inventory(product, quantity):
        """Release reserved inventory (for order cancellation)"""
        if not hasattr(product, 'inventory'):
            return False
        
        inventory = product.inventory
        if inventory.quantity_reserved >= quantity:
            inventory.quantity_reserved -= quantity
            inventory.save()
            return True
        return False
    
    @staticmethod
    def confirm_inventory(product, quantity):
        """Confirm inventory sale (release and decrement available)"""
        if not hasattr(product, 'inventory'):
            return False
        
        inventory = product.inventory
        if inventory.quantity_reserved >= quantity and inventory.quantity_available >= quantity:
            inventory.quantity_reserved -= quantity
            inventory.quantity_available -= quantity
            inventory.quantity_sold += quantity
            inventory.save()
            return True
        return False