from rest_framework import serializers
from products.models import Category, Brand, Product, ProductImage, ProductReview, ProductInventory

class CategorySerializer(serializers.ModelSerializer):
    """Category serializer"""
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'description', 'image', 'position', 'is_active', 'product_count')
        read_only_fields = ('id', 'product_count')
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class BrandSerializer(serializers.ModelSerializer):
    """Brand serializer"""
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Brand
        fields = ('id', 'name', 'slug', 'description', 'logo', 'website', 'is_active', 'product_count')
        read_only_fields = ('id', 'product_count')
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class ProductImageSerializer(serializers.ModelSerializer):
    """Product image serializer"""
    
    class Meta:
        model = ProductImage
        fields = ('id', 'image', 'alt_text', 'is_primary', 'position')
        read_only_fields = ('id',)


class ProductInventorySerializer(serializers.ModelSerializer):
    """Product inventory serializer"""
    quantity_on_hand = serializers.ReadOnlyField()
    needs_reorder = serializers.ReadOnlyField()
    
    class Meta:
        model = ProductInventory
        fields = ('id', 'quantity_available', 'quantity_reserved', 'quantity_sold',
                 'quantity_on_hand', 'reorder_level', 'needs_reorder', 'warehouse_location')
        read_only_fields = ('quantity_sold',)


class ProductReviewSerializer(serializers.ModelSerializer):
    """Product review serializer"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = ProductReview
        fields = ('id', 'rating', 'title', 'comment', 'user_name', 'user_email', 
                 'is_verified_purchase', 'created_at', 'updated_at')
        read_only_fields = ('id', 'is_verified_purchase', 'created_at', 'updated_at')


class ProductListSerializer(serializers.ModelSerializer):
    """Product list serializer (for listing)"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    primary_image = serializers.SerializerMethodField()
    final_price = serializers.ReadOnlyField()
    discount_amount = serializers.ReadOnlyField()
    review_count = serializers.SerializerMethodField()
    avg_rating = serializers.SerializerMethodField()
    quantity_on_hand = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ('id', 'sku', 'name', 'slug', 'price', 'discount_price', 'discount_percentage',
                 'final_price', 'discount_amount', 'category_name', 'brand_name', 'primary_image',
                 'is_featured', 'review_count', 'avg_rating', 'quantity_on_hand', 'meta_title')
        read_only_fields = ('id', 'slug', 'final_price', 'discount_amount')
    
    def get_primary_image(self, obj):
        image = obj.images.filter(is_primary=True).first()
        if image:
            return ProductImageSerializer(image).data
        # Return first image if no primary
        image = obj.images.first()
        if image:
            return ProductImageSerializer(image).data
        return None
    
    def get_review_count(self, obj):
        return obj.reviews.filter(is_approved=True).count()
    
    def get_avg_rating(self, obj):
        reviews = obj.reviews.filter(is_approved=True)
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return 0
    
    def get_quantity_on_hand(self, obj):
        if hasattr(obj, 'inventory'):
            return obj.inventory.quantity_on_hand
        return 0


class ProductDetailSerializer(serializers.ModelSerializer):
    """Product detail serializer"""
    category = CategorySerializer(read_only=True)
    brand = BrandSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True, source='reviews.filter_reviewed')
    inventory = ProductInventorySerializer(read_only=True)
    final_price = serializers.ReadOnlyField()
    discount_amount = serializers.ReadOnlyField()
    review_count = serializers.SerializerMethodField()
    avg_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ('id', 'sku', 'name', 'slug', 'description', 'price', 'discount_price',
                 'discount_percentage', 'final_price', 'discount_amount', 'specifications',
                 'category', 'brand', 'images', 'reviews', 'inventory', 'is_active',
                 'is_featured', 'meta_title', 'meta_description', 'meta_keywords',
                 'review_count', 'avg_rating', 'created_at', 'updated_at')
        read_only_fields = ('id', 'slug', 'created_at', 'updated_at', 'final_price', 'discount_amount')


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """Product create/update serializer (admin only)"""
    
    class Meta:
        model = Product
        fields = ('id', 'sku', 'name', 'description', 'price', 'cost_price', 'discount_price',
                 'discount_percentage', 'specifications', 'category', 'brand', 'is_active',
                 'is_featured', 'meta_title', 'meta_description', 'meta_keywords')
        read_only_fields = ('id',)