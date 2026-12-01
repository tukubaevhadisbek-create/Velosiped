from django.db import transaction
from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import serializers, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveDestroyAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .filters import ProductFilter
from .models import (
    Brand,
    CallbackRequest,
    Cart,
    CartItem,
    Category,
    Comparison,
    Favorite,
    Order,
    OrderItem,
    Product,
    ProductImage,
    ProductSpec,
    Review,
)
from .permissions import IsAdminOrReadOnly
from .serializers import (BrandSerializer,CallbackRequestSerializer,CartItemSerializer,CartSerializer,CategorySerializer,CheckoutSerializer,ComparisonSerializer,FavoriteSerializer,LoginSerialiser,OrderItemSerializer,OrderSerializer,ProductImageSerializer,ProductSerializer,ProductSpecSerializer,ProfileSerializer,Register,ReviewSerializer,)


def home(request):
    return render(request, 'base.html')

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'order']

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        return queryset


class BrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']


class ProductListCreateView(ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'description', 'short_description', 'sku', 'brand__name', 'category__name']
    ordering_fields = ['name', 'price', 'created_at', 'motor_power', 'max_speed', 'range_km', 'weight_kg']

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand').prefetch_related('images', 'extra_specs')
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True, category__is_active=True)
        return queryset


class ProductRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'slug'

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand').prefetch_related('images', 'extra_specs')
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True, category__is_active=True)
        return queryset


class ProductImageViewSet(viewsets.ModelViewSet):
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['product', 'is_main']
    ordering_fields = ['order']

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(product__is_active=True, product__category__is_active=True)
        return queryset


class ProductSpecViewSet(viewsets.ModelViewSet):
    queryset = ProductSpec.objects.all()
    serializer_class = ProductSpecSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['product']
    search_fields = ['name', 'value']
    ordering_fields = ['order', 'name']

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(product__is_active=True, product__category__is_active=True)
        return queryset


class ReviewListCreateView(ListCreateAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['product', 'rating']
    ordering_fields = ['rating', 'created_at']

    def get_queryset(self):
        queryset = Review.objects.select_related('product')
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_published=True, product__is_active=True, product__category__is_active=True)
        return queryset

    def perform_create(self, serializer):
        serializer.save(is_published=False)


class ReviewRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_published=True, product__is_active=True, product__category__is_active=True)
        return queryset


class OrderListCreateView(ListCreateAPIView):
    queryset = Order.objects.prefetch_related('items')
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'delivery_method', 'payment_method']
    search_fields = ['customer_name', 'phone', 'email']
    ordering_fields = ['created_at', 'status']


class OrderRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.prefetch_related('items')
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.order_by('id')
    serializer_class = OrderItemSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['order', 'product']


class CallbackRequestListCreateView(ListCreateAPIView):
    queryset = CallbackRequest.objects.all()
    serializer_class = CallbackRequestSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_processed', 'product']
    search_fields = ['name', 'phone']
    ordering_fields = ['created_at']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAdminUser()]

    def perform_create(self, serializer):
        serializer.save(is_processed=False)


class CallbackRequestRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = CallbackRequest.objects.all()
    serializer_class = CallbackRequestSerializer
    permission_classes = [IsAdminUser]


class StatisticView(ListAPIView):
    permission_classes = [IsAdminUser]
    pagination_class = None

    def list(self, request, *args, **kwargs):
        statistic = {
            'categories': Category.objects.count(),
            'brands': Brand.objects.count(),
            'products': Product.objects.count(),
            'active_products': Product.objects.filter(is_active=True).count(),
            'in_stock': Product.objects.filter(stock__gt=0).count(),
            'out_of_stock': Product.objects.filter(stock=0).count(),
            'reviews': Review.objects.count(),
            'orders': Order.objects.count(),
            'new_orders': Order.objects.filter(status=Order.Status.NEW).count(),
            'completed_orders': Order.objects.filter(status=Order.Status.DONE).count(),
            'callback_requests': CallbackRequest.objects.count(),
            'unprocessed_callbacks': CallbackRequest.objects.filter(is_processed=False).count(),
        }
        return Response(statistic)


class CartView(RetrieveDestroyAPIView):
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return cart

    def perform_destroy(self, instance):
        instance.items.all().delete()


class CartItemListCreateView(ListCreateAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return CartItem.objects.none()
        return CartItem.objects.filter(cart__user=self.request.user).select_related('product').order_by('id')

    def perform_create(self, serializer):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        serializer.save(cart=cart)


class CartItemRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    serializer_class = CartItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return CartItem.objects.none()
        return CartItem.objects.filter(cart__user=self.request.user).select_related('product').order_by('id')


class FavoriteListCreateView(ListCreateAPIView):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Favorite.objects.none()
        return Favorite.objects.filter(user=self.request.user).select_related('product').order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FavoriteRetrieveDestroyAPIView(RetrieveDestroyAPIView):
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Favorite.objects.none()
        return Favorite.objects.filter(user=self.request.user).select_related('product')


class ComparisonListCreateView(ListCreateAPIView):
    serializer_class = ComparisonSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Comparison.objects.none()
        return Comparison.objects.filter(user=self.request.user).select_related('product').order_by('created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ComparisonRetrieveDestroyAPIView(RetrieveDestroyAPIView):
    serializer_class = ComparisonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Comparison.objects.none()
        return Comparison.objects.filter(user=self.request.user).select_related('product')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def checkout(request):
    serializer = CheckoutSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    cart = Cart.objects.filter(user=request.user).first()
    if cart is None or not cart.items.exists():
        return Response({'detail': 'Корзина пуста.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        items = list(cart.items.all())
        products = {
            product.pk: product
            for product in Product.objects.select_related('category')
            .select_for_update()
            .filter(pk__in=[item.product_id for item in items])
        }

        order = serializer.save(user=request.user)

        for item in items:
            product = products[item.product_id]

            if not product.is_active or not product.category.is_active:
                raise serializers.ValidationError(
                    {'detail': f'Товар «{product.name}» сейчас недоступен.'}
                )
            if product.stock < item.quantity:
                raise serializers.ValidationError(
                    {'detail': f'Товара «{product.name}» осталось только {product.stock} шт.'}
                )

            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=item.quantity,
            )
            product.stock -= item.quantity
            product.save(update_fields=['stock', 'updated_at'])

        cart.items.all().delete()

    return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile(request):
    if request.method == 'PATCH':
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
    else:
        serializer = ProfileSerializer(request.user)
    return Response(serializer.data)


class MyOrdersView(ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Order.objects.none()
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


@api_view(['POST'])
def register(request):
    serializers_ = Register(data=request.data)
    if serializers_.is_valid():
        user = serializers_.save()

        return Response(
            {
                'Answer': 'Successfull',
                'username': user.username,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(
        serializers_.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(['POST'])
def login(request):
    serializers_ = LoginSerialiser(data=request.data)
    if serializers_.is_valid():
        user = serializers_.validated_data['user']

        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'massages': 'Login Successfull',
            'token': token.key,
        })
    return Response(
        serializers_.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(['POST'])
def logout(request):
    if request.user.is_authenticated:
        Token.objects.filter(user=request.user).delete()
        return Response({
            'massages': 'Logout successfull',
        })
    return Response({
        'massages': 'Не был авторизован!',
    })
