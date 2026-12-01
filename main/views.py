from rest_framework import viewsets
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, ListAPIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import render
from .permissions import IsAdminOrReadOnly
from .models import Category, Brand, Product, ProductImage, ProductSpec, Review, Order, OrderItem, CallbackRequest
from .serializers import Register,LoginSerialiser,CategorySerializer, BrandSerializer, ProductSerializer, ProductImageSerializer, ProductSpecSerializer, ReviewSerializer, OrderSerializer, OrderItemSerializer, CallbackRequestSerializer
from rest_framework.decorators import api_view
from rest_framework.authtoken.models import Token
from rest_framework import status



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
    filterset_fields = ['category', 'brand', 'frame_material', 'brake_type', 'is_foldable', 'is_featured', 'is_new', 'motor_power', 'battery_capacity', 'wheel_size']
    search_fields = ['name', 'description', 'short_description', 'sku', 'brand__name', 'category__name']
    ordering_fields = ['name', 'price', 'created_at', 'motor_power', 'max_speed', 'range_km', 'weight_kg']

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand')
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True, category__is_active=True)
        return queryset


class ProductRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = 'slug'

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand')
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
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'delivery_method', 'payment_method']
    search_fields = ['customer_name', 'phone', 'email']
    ordering_fields = ['created_at', 'status']


class OrderRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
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
            'unprocessed_callbacks': CallbackRequest.objects.filter(is_processed=False).count()
        }
        return Response(statistic)

@api_view(['POST'])
def register (request):

    serializers = Register(data = request.data)
    if serializers.is_valid():
        user = serializers.save()

        return Response(
                {
                    'Answer':'Successfull',
                    'username':user.username
                },
                status= status.HTTP_201_CREATED
            )
    return Response(
        serializers.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

@api_view(['POST'])
def login(request):
    serializers = LoginSerialiser(
        data = request.data
    )
    if serializers.is_valid():
        user = serializers.validated_data['user']

        token, created = Token.objects.get_or_create(
            user = user 
        )
        return Response({
            'massages':'Login Successfull',
            'token':token.key
        })
    return Response(
        serializers.errors,
        status=400
    )

@api_view(['POST'])
def logout (request):
    if request.user.is_authenticated:
        Token.objects.filter(
            user=request.user
        ).delete()
        return Response({
            'massages':'Logout successfull'
        })
    return Response({
        'massages':'Не был авторизован!'
    })

