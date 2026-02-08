import django_filters
from products.models import Product

class ProductFilter(django_filters.FilterSet):
    """Product filter for advanced search"""
    
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    category = django_filters.CharFilter(field_name='category__id', lookup_expr='exact')
    brand = django_filters.CharFilter(field_name='brand__id', lookup_expr='exact')
    
    # Price range
    price_min = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    price_max = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    
    # Stock
    in_stock = django_filters.BooleanFilter(
        method='filter_in_stock',
        label='In Stock'
    )
    
    # Featured
    is_featured = django_filters.BooleanFilter(field_name='is_featured')
    
    # Discount
    on_sale = django_filters.BooleanFilter(
        method='filter_on_sale',
        label='On Sale'
    )
    
    class Meta:
        model = Product
        fields = ['name', 'category', 'brand', 'price_min', 'price_max', 'in_stock', 'is_featured', 'on_sale']
    
    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(inventory__quantity_on_hand__gt=0)
        return queryset
    
    def filter_on_sale(self, queryset, name, value):
        if value:
            return queryset.filter(discount_percentage__isnull=False) | queryset.filter(discount_price__isnull=False)
        return queryset