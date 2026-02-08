"""Django admin configuration for products app"""
from django.contrib import admin
from django.utils.html import format_html
from products.models import Category, Brand, Product, ProductImage, ProductReview, ProductInventory

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'product_count', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'product_count', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text', 'is_primary', 'position')


class ProductInventoryInline(admin.StackedInline):
    model = ProductInventory
    extra = 0
    fields = ('quantity_available', 'quantity_reserved', 'reorder_level', 'warehouse_location')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'price', 'final_price', 'stock_status', 'is_active', 'is_featured')
    list_filter = ('is_active', 'is_featured', 'category', 'brand', 'created_at')
    search_fields = ('name', 'sku', 'description')
    readonly_fields = ('created_at', 'updated_at', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductInventoryInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('sku', 'name', 'slug', 'description')
        }),
        ('Classification', {
            'fields': ('category', 'brand')
        }),
        ('Pricing', {
            'fields': ('price', 'cost_price', 'discount_price', 'discount_percentage')
        }),
        ('Specifications', {
            'fields': ('specifications',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )
    
    def stock_status(self, obj):
        if hasattr(obj, 'inventory'):
            if obj.inventory.quantity_on_hand > obj.inventory.reorder_level:
                color = 'green'
                status = 'In Stock'
            elif obj.inventory.quantity_on_hand > 0:
                color = 'orange'
                status = 'Low Stock'
            else:
                color = 'red'
                status = 'Out of Stock'
            return format_html(
                '<span style="color: {}; font-weight: bold;">{}</span>',
                color,
                status
            )
        return 'No Inventory'
    stock_status.short_description = 'Stock Status'
    
    def final_price(self, obj):
        return f"${obj.final_price:.2f}"
    final_price.short_description = 'Final Price'


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'is_approved', 'is_verified_purchase', 'created_at')
    list_filter = ('is_approved', 'is_verified_purchase', 'rating', 'created_at')
    search_fields = ('product__name', 'user__email', 'title', 'comment')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Product & User', {
            'fields': ('product', 'user')
        }),
        ('Review Content', {
            'fields': ('rating', 'title', 'comment')
        }),
        ('Status', {
            'fields': ('is_approved', 'is_verified_purchase')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )