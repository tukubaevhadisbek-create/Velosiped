from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('categories', views.CategoryViewSet, basename='category')
router.register('brands', views.BrandViewSet, basename='brand')
router.register('product-images', views.ProductImageViewSet, basename='product-image')
router.register('product-specs', views.ProductSpecViewSet, basename='product-spec')
router.register('order-items', views.OrderItemViewSet, basename='order-item')

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('products/', views.ProductListCreateView.as_view(), name='products'),
    path('products/<slug:slug>/', views.ProductRetrieveUpdateDestroyAPIView.as_view(), name='product_detail'),
    path('reviews/', views.ReviewListCreateView.as_view(), name='reviews'),
    path('reviews/<int:pk>/', views.ReviewRetrieveUpdateDestroyAPIView.as_view(), name='review_detail'),
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/items/', views.CartItemListCreateView.as_view(), name='cart_items'),
    path('cart/items/<int:pk>/', views.CartItemRetrieveUpdateDestroyAPIView.as_view(), name='cart_item_detail'),
    path('favorites/', views.FavoriteListCreateView.as_view(), name='favorites'),
    path('favorites/<int:pk>/', views.FavoriteRetrieveDestroyAPIView.as_view(), name='favorite_detail'),
    path('comparisons/', views.ComparisonListCreateView.as_view(), name='comparisons'),
    path('comparisons/<int:pk>/', views.ComparisonRetrieveDestroyAPIView.as_view(), name='comparison_detail'),
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.MyOrdersView.as_view(), name='my_orders'),
    path('orders/', views.OrderListCreateView.as_view(), name='orders'),
    path('orders/<int:pk>/', views.OrderRetrieveUpdateDestroyAPIView.as_view(), name='order_detail'),
    path('callbacks/', views.CallbackRequestListCreateView.as_view(), name='callbacks'),
    path('callbacks/<int:pk>/', views.CallbackRequestRetrieveUpdateDestroyAPIView.as_view(), name='callback_detail'),
    path('profile/', views.profile, name='profile'),
    path('statistics/', views.StatisticView.as_view(), name='statistics'),
    path('', include(router.urls)),
]
