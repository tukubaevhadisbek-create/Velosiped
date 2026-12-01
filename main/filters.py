from django_filters import rest_framework as django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    in_stock = django_filters.BooleanFilter(method='filter_in_stock')
    category_slug = django_filters.CharFilter(field_name='category__slug')
    brand_slug = django_filters.CharFilter(field_name='brand__slug')

    class Meta:
        model = Product
        fields = [
            'category', 'brand', 'frame_material', 'brake_type', 'is_foldable',
            'is_featured', 'is_new', 'motor_power', 'battery_capacity', 'wheel_size',
        ]

    def filter_in_stock(self, queryset, name, value):
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)
