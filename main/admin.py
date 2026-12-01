from django.contrib import admin
from .models import Category,Brand,Product,ProductImage,ProductSpec,Review,Order,OrderItem,CallbackRequest

admin.site.register(Category)
admin.site.register(Brand)
admin.site.register(Product)
admin.site.register(ProductImage)
admin.site.register(ProductSpec)
admin.site.register(Review)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(CallbackRequest)

