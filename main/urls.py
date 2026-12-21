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
    path('category/<slug:slug>/', views.category, name='category'),
    path('products/', views.ProductListCreateView.as_view(), name='products'),
    path('products/<slug:slug>/', views.ProductRetrieveUpdateDestroyAPIView.as_view(), name='product_api_detail'),    path('reviews/', views.ReviewListCreateView.as_view(), name='reviews'),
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
    path('subscribe/', views.subscribe, name='subscribe'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('about/', views.about, name='about'),
    path('pol_sog/', views.pol_sog, name='pol_sog'),
    path('velo_master/', views.velo_master, name='velo_master'),
    path('hra/', views.hra, name='hra'),
    path('contact_new/', views.contact_new, name='contact_new'),
    path('garanty/', views.garanty, name='garanty'),
    path('dostavka/', views.dostavka, name='dostavka'),
    path('blog/', views.blog, name='blog'),
    path('blog/<int:pk>/', views.article_detail, name='article_detail'),
    path('cart-page/', views.cart_page, name='cart_page'),
    path('cart-add/<slug:slug>/', views.cart_add, name='cart_add'),
    path('one-click/<slug:slug>/',views.one_click_order,name='one_click_order'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/success/<int:order_id>/',views.checkout_success,name='checkout_success'),
    path('order-tracking/<int:order_id>/',views.order_tracking,name='order_tracking'),
    path('account/', views.account, name='account'),
    path('account/favorites/', views.account_favorites, name='account_favorites'),
    path('favorite-toggle/<int:product_id>/', views.favorite_toggle, name='favorite_toggle'),
    path('account/logout/', views.account_logout, name='account_logout'),
    path('account/login/', views.account_login, name='account_login'),
    path('account/register/', views.account_register, name='account_register'),
    path('search/', views.search, name='search'),
]