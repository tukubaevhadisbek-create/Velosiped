from django.contrib import admin
from .models import (BrandWarranty,Brand,CallbackRequest,Cart,CartItem,Category,Comparison,Favorite,Order,OrderItem,Product,ProductImage,ProductSpec,Review,)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'is_active')
    list_editable = ('order', 'is_active')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class ProductSpecInline(admin.TabularInline):
    model = ProductSpec
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'brand', 'price', 'stock', 'is_active', 'is_featured', 'is_new')
    list_editable = ('price', 'stock', 'is_active', 'is_featured', 'is_new')
    list_filter = ('category', 'brand', 'is_active', 'is_featured', 'is_new', 'frame_material', 'brake_type')
    search_fields = ('name', 'sku', 'short_description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductSpecInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'product', 'rating', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('is_published', 'rating')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'status', 'delivery_method', 'payment_method', 'created_at')
    list_editable = ('status',)
    list_filter = ('status', 'delivery_method', 'payment_method')
    search_fields = ('customer_name', 'phone', 'email')
    inlines = [OrderItemInline]


from django.contrib import admin
from .models import CallbackRequest


@admin.register(CallbackRequest)
class CallbackRequestAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "phone",
        "email",
        "company",
        "is_processed",
        "created_at"
    )

    list_filter = ("is_processed", "created_at")

    search_fields = (
        "name",
        "phone",
        "email",
        "company"
    )

    list_editable = ("is_processed",)

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    inlines = [CartItemInline]


admin.site.register(Favorite)
admin.site.register(Comparison)

from .models import Article


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "created_at", "is_published")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "text")
    list_editable = ("is_published",)

@admin.register(BrandWarranty)
class BrandWarrantyAdmin(admin.ModelAdmin):
    list_display = ("brand", "warranty_months", "additional_warranty", "order", "is_active")
    list_display_links = ("brand",)
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("brand__name",)
    ordering = ("order", "brand__name")

    fieldsets = (
        ("Основная информация", {"fields": ("brand", "warranty_months", "additional_warranty")}),
        ("Дополнительная информация", {"fields": ("description", "order", "is_active")}),
    )