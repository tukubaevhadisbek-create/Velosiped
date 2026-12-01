from django.contrib.auth import views
from django.urls import path,include
from . import views


urlpatterns = [
    
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/items/', views.CartItemListCreateView.as_view(), name='cart_items'),
    path('cart/items/<int:pk>/', views.CartItemRetrieveUpdateDestroyAPIView.as_view(), name='cart_item_detail'),

    path('favorites/', views.FavoriteListCreateView.as_view(), name='favorites'),
    path('favorites/<int:pk>/', views.FavoriteRetrieveDestroyAPIView.as_view(), name='favorite_detail'),

    path('comparisons/', views.ComparisonListCreateView.as_view(), name='comparisons'),
    path('comparisons/<int:pk>/', views.ComparisonRetrieveDestroyAPIView.as_view(), name='comparison_detail'),

    path('checkout/', views.checkout, name='checkout'),
    path('profile/', views.profile, name='profile'),
    path('my-orders/', views.MyOrdersView.as_view(), name='my_orders'),
]
