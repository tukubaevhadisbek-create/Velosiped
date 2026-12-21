from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import serializers, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import (ListAPIView,ListCreateAPIView,RetrieveDestroyAPIView,RetrieveUpdateDestroyAPIView,)
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from .filters import ProductFilter
from .models import (Product,Subscriber,BrandWarranty,Article,Brand,CallbackRequest,Cart,CartItem,Category,Comparison,Favorite,Order,OrderItem,ProductImage,ProductSpec,Review,)
from .permissions import IsAdminOrReadOnly
from .serializers import (BrandSerializer,CallbackRequestSerializer,CartItemSerializer,CartSerializer,CategorySerializer,CheckoutSerializer,ComparisonSerializer,FavoriteSerializer,LoginSerialiser,OrderItemSerializer,OrderSerializer,ProductImageSerializer,ProductSerializer,ProductSpecSerializer,ProfileSerializer,Register,ReviewSerializer,)
import re
from django.contrib.auth import login as django_login
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from django.contrib.auth import logout as django_logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.views.decorators.http import require_POST
from .forms import SubscriberForm,ContactForm
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from decimal import Decimal, InvalidOperation
from django.db.models import F,Q
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

def home(request):
    products = Product.objects.filter(
        is_active=True,
        is_new=True
    ).order_by('-created_at')[:3]

    featured_products = Product.objects.filter(
        is_active=True,
        is_featured=True
    ).order_by('-created_at')[:3]

    equipment_products = Product.objects.filter(
        is_active=True,
        category__name__iexact='Экипировка'
    ).order_by('-created_at')[:3]

    reviews = Article.objects.filter(
    is_published=True).order_by("-created_at")[:4]

    return render(request, 'index.html', {
        'reviews': reviews,
        'products': products,
        'featured_products': featured_products,
        'equipment_products': equipment_products
    })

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


@require_POST
def subscribe(request):
    form = SubscriberForm(request.POST)

    if form.is_valid():
        subscriber, created = Subscriber.objects.get_or_create(
            email=form.cleaned_data['email'].lower()
        )

        if created:
            messages.success(request, 'Благодарим за подписку!', extra_tags='subscription')
        else:
            messages.info(request, 'Вы уже подписаны.', extra_tags='subscription')
    else:
        messages.error(request, 'Проверьте email и согласие.', extra_tags='subscription')

    return redirect('home')



def product_detail(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(
        pk=product.pk
    ).select_related(
        'brand'
    ).order_by('-created_at')[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }

    return render(request, 'product_detail.html', context)

def about(request):
    return render(request, 'o_nac.html')

def pol_sog(request):
    return render(request, 'pol_sog.html')

def velo_master(request):
    return render(request, 'velo_master.html')

def hra(request):
    return render(request, 'hra.html')

def contact_new(request):
    return render(request, 'contact_new.html')

def contact_new(request):

    if request.method == 'POST':
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Ваше сообщение успешно отправлено!'
            )

            return redirect(request.path)

    else:
        form = ContactForm()

    return render(request, 'contact_new.html', {
        'form': form,
    })
def garanty(request):
    warranties = list(
        BrandWarranty.objects.filter(
            is_active=True
        ).select_related('brand').order_by('brand__name')
    )

    middle = (len(warranties) + 1) // 2

    context = {
        'warranties_left': warranties[:middle],
        'warranties_right': warranties[middle:],
    }

    return render(request, 'garanty.html', context)

def dostavka(request):
    return render(request, 'dostavka.html')

def blog(request):
    articles = Article.objects.filter(
        is_published=True
    ).order_by('-created_at')

    show_all = request.GET.get('all') == '1'

    context = {
        'articles': articles if show_all else articles[:6],
        'show_all': show_all,
        'has_more': articles.count() > 6,
    }

    return render(request, 'blog.html', context)


def article_detail(request, pk):
    article = get_object_or_404(
        Article,
        pk=pk,
        is_published=True
    )

    return render(request, 'article_detail.html', {
        'article': article,
    })

def category(request, slug):
    category = get_object_or_404(
        Category,
        slug=slug,
        is_active=True
    )

    products = Product.objects.filter(
        category=category,
        is_active=True
    ).select_related('brand').prefetch_related('images')

    categories = Category.objects.filter(
        is_active=True
    ).order_by('order', 'name')

    brands = Brand.objects.filter(
        products__category=category,
        products__is_active=True
    ).distinct()

    section_name = ''

    if 'велосипед' in category.name.lower():
        section_name = 'Велосипеды'

    if request.GET.get('in_stock') == '1':
        products = products.filter(stock__gt=0)

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price:
        try:
            value = Decimal(min_price)
            if value.is_finite() and value >= 0:
                products = products.filter(price__gte=value)
        except InvalidOperation:
            pass

    if max_price:
        try:
            value = Decimal(max_price)
            if value.is_finite() and value >= 0:
                products = products.filter(price__lte=value)
        except InvalidOperation:
            pass

    selected_brands = [
        int(value)
        for value in request.GET.getlist('brand')
        if value.isascii() and value.isdigit()
        and len(value) <= 18
    ]

    if selected_brands:
        products = products.filter(
            brand_id__in=selected_brands
        )

    selected_materials = request.GET.getlist('material')

    if selected_materials:
        products = products.filter(
            frame_material__in=selected_materials
        )

    sort = request.GET.get('sort', 'new')

    ordering = {
        'new': '-created_at',
        'price_asc': 'price',
        'price_desc': '-price',
        'name': 'name',
    }

    products = products.order_by(
        ordering.get(sort, '-created_at'),
        'pk'
    )

    paginator = Paginator(products, 11)

    products = paginator.get_page(
        request.GET.get('page')
    )

    colors = [
        '#eeeeee', '#39c9c1', '#b5bba5',
        '#cd8641', '#800020', '#42a5f5',
        '#ffff00', '#008000', '#ffd700',
        '#ff7043', '#a0522d', '#ff0000',
        '#00ff00', '#424242', '#ff9800',
        '#dddddd', '#79576e', '#ffc0cb',
        '#bdbdbd', '#808080', '#0000ff',
        '#333333', '#14284d', '#8a2be2',
        '#000000',
    ]

    query = request.GET.copy()
    query.pop('page', None)

    context = {
        'category': category,
        'products': products,
        'categories': categories,
        'brands': brands,
        'section_name': section_name,
        'materials': Product.FrameMaterial.choices,
        'selected_brands': selected_brands,
        'selected_materials': selected_materials,
        'colors': colors,
        'sort': sort,
        'layout': request.GET.get('layout', '3'),
        'filter_query': query.urlencode(),
    }

    return render(request, 'category.html', context)



@require_POST
def cart_add(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    if not request.user.is_authenticated:
        messages.error(request, 'Войдите в аккаунт, чтобы добавить товар в корзину.')
        return redirect(product.get_absolute_url())

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    with transaction.atomic():

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        cart = Cart.objects.select_for_update().get(pk=cart.pk)

        item = CartItem.objects.filter(
            cart=cart,
            product=product
        ).first()

        current_quantity = item.quantity if item else 0

        if current_quantity + quantity > product.stock:

            messages.error(request, 'Недостаточно товара на складе.')

            return redirect(product.get_absolute_url())

        if item:

            item.quantity += quantity
            item.save(update_fields=['quantity'])

        else:

            CartItem.objects.create(
                cart=cart,
                product=product,
                quantity=quantity
            )

    return redirect('cart_page')


def cart_page(request):

    items = CartItem.objects.none()

    if request.user.is_authenticated:

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        if request.method == 'POST':

            action = request.POST.get('action')

            with transaction.atomic():

                cart = Cart.objects.select_for_update().get(pk=cart.pk)

                if action == 'clear':

                    cart.items.all().delete()

                elif action in ['plus', 'minus', 'remove']:

                    try:
                        item_id = int(request.POST.get('item_id'))
                    except (ValueError, TypeError):
                        return redirect('cart_page')

                    item = get_object_or_404(
                        CartItem,
                        id=item_id,
                        cart=cart
                    )

                    if action == 'plus':

                        if item.quantity < item.product.stock:

                            item.quantity += 1
                            item.save(update_fields=['quantity'])

                        else:

                            messages.error(
                                request,
                                'Достигнуто максимальное количество товара.'
                            )

                    elif action == 'minus':

                        if item.quantity > 1:

                            item.quantity -= 1
                            item.save(update_fields=['quantity'])

                    elif action == 'remove':

                        item.delete()

            return redirect('cart_page')

        items = cart.items.select_related(
            'product',
            'product__brand'
        ).prefetch_related('product__images')

    total = Decimal('0')
    total_without_discount = Decimal('0')

    for item in items:

        product = item.product

        total += product.price * item.quantity

        old_price = product.old_price

        if not old_price or old_price < product.price:
            old_price = product.price

        total_without_discount += old_price * item.quantity

    discount = total_without_discount - total

    category_ids = items.values_list(
        'product__category_id',
        flat=True
    )

    related_products = Product.objects.filter(
        is_active=True,
        category__is_active=True
    ).exclude(
        pk__in=items.values_list('product_id', flat=True)
    ).select_related('brand')

    if items.exists():

        related_products = related_products.filter(
            category_id__in=category_ids
        )

    related_products = related_products.order_by('-created_at')[:4]

    context = {
        'items': items,
        'total': total,
        'total_without_discount': total_without_discount,
        'discount': discount,
        'related_products': related_products,
    }

    return render(request, 'cart.html', context)


@require_POST
def one_click_order(request, slug):

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        category__is_active=True
    )

    name = request.POST.get('name', '').strip()
    phone = request.POST.get('phone', '').strip()

    phone_digits = re.sub(r'\D', '', phone)

    if not name or len(name) > 100:
        messages.error(request, 'Укажите корректное имя.')
        return redirect(product.category.get_absolute_url())

    if len(phone) > 30 or not 7 <= len(phone_digits) <= 15:
        messages.error(request, 'Укажите корректный номер телефона.')
        return redirect(product.category.get_absolute_url())

    if product.stock <= 0:
        messages.error(request, 'Товара нет в наличии.')
        return redirect(product.category.get_absolute_url())

    CallbackRequest.objects.create(
        name=name,
        phone=phone,
        product=product,
        message='Заказ в один клик',
        is_processed=False
    )

    messages.success(
        request,
        'Ваша заявка принята! Наш менеджер свяжется с вами.'
    )

    return redirect(product.category.get_absolute_url())

def checkout(request):

    if not request.user.is_authenticated:
        return redirect('cart_page')

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.select_related('product')

    if not items.exists():
        return redirect('cart_page')

    if request.method == 'POST':

        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        city = request.POST.get('city', '').strip()
        street = request.POST.get('street', '').strip()
        house = request.POST.get('house', '').strip()
        apartment = request.POST.get('apartment', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        comment = request.POST.get('comment', '').strip()

        delivery_method = request.POST.get('delivery_method')
        payment_method = request.POST.get('payment_method')

        customer_name = f'{first_name} {last_name}'.strip()

        address_parts = [city, street, house]

        if apartment:
            address_parts.append(f'кв. {apartment}')

        address = ', '.join(
            part for part in address_parts if part
        )

        errors = []

        if not first_name or not last_name:
            errors.append('Укажите имя и фамилию.')

        if len(customer_name) > 150:
            errors.append('Имя слишком длинное.')

        if len(phone) > 30 or not 7 <= len(re.sub(r'\D', '', phone)) <= 15:
            errors.append('Укажите корректный телефон.')

        try:
            validate_email(email)
        except ValidationError:
            errors.append('Укажите корректный E-mail.')

        if len(email) > 254:
            errors.append('E-mail слишком длинный.')

        if delivery_method not in ['courier', 'pickup']:
            errors.append('Выберите способ доставки.')

        if payment_method not in ['card', 'cash']:
            errors.append('Выберите доступный способ оплаты.')

        if delivery_method == 'courier':
            if not city or not street or not house:
                errors.append('Укажите полный адрес доставки.')

        if len(address) > 300:
            errors.append('Адрес слишком длинный.')

        if len(comment) > 2000:
            errors.append('Комментарий слишком длинный.')

        if errors:

            for error in errors:
                messages.error(request, error)

        else:

            try:

                with transaction.atomic():

                    cart = Cart.objects.select_for_update().get(
                        pk=cart.pk
                    )

                    cart_items = list(
                        CartItem.objects.filter(cart=cart)
                        .order_by('product_id')
                    )

                    if not cart_items:
                        raise ValidationError('Корзина пуста.')

                    order = Order.objects.create(
                        user=request.user,
                        customer_name=customer_name,
                        phone=phone,
                        email=email,
                        delivery_method=delivery_method,
                        address=address if delivery_method == 'courier' else '',
                        payment_method=payment_method,
                        comment=comment,
                        status=Order.Status.NEW
                    )

                    for item in cart_items:

                        product = Product.objects.select_for_update().get(
                            pk=item.product_id
                        )

                        if item.quantity < 1:
                            raise ValidationError(
                                'Некорректное количество товара.'
                            )

                        updated = Product.objects.filter(
                            pk=product.pk,
                            is_active=True,
                            category__is_active=True,
                            stock__gte=item.quantity
                        ).update(
                            stock=F('stock') - item.quantity
                        )

                        if not updated:
                            raise ValidationError(
                                f'Товар {product.name} недоступен '
                                f'в выбранном количестве.'
                            )

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            price=product.price,
                            quantity=item.quantity
                        )

                    cart.items.all().delete()

                return redirect(
                    'checkout_success',
                    order_id=order.id
                )

            except ValidationError as error:

                messages.error(
                    request,
                    ' '.join(error.messages)
                )

    total = sum(
        (item.subtotal for item in items),
        Decimal('0')
    )

    quantity = sum(
        item.quantity for item in items
    )

    context = {
        'items': items,
        'total': total,
        'quantity': quantity,
    }

    return render(
        request,
        'checkout.html',
        context
    )


def checkout_success(request, order_id):

    if not request.user.is_authenticated:
        return redirect('cart_page')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    context = {
        'confirmed_order': order,
        'total': order.total,
        'quantity': sum(
            item.quantity for item in order.items.all()
        ),
        'items': [],
    }

    return render(
        request,
        'checkout.html',
        context
    )


def order_tracking(request, order_id):

    if not request.user.is_authenticated:
        return redirect('cart_page')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'order_tracking.html',
        {'order': order}
    )

def account(request):
    section = request.GET.get('section', 'orders')

    if section not in ['orders', 'personal', 'password', 'favorites']:
        section = 'orders'

    orders = Order.objects.none()
    favorites = Favorite.objects.none()
    password_form = None

    if request.user.is_authenticated:
        orders = Order.objects.filter(
            user=request.user
        ).prefetch_related('items__product').order_by('-created_at')

        favorites = Favorite.objects.filter(
            user=request.user,
            product__is_active=True
        ).select_related('product').order_by('-created_at')

        password_form = PasswordChangeForm(request.user)

        if request.method == 'POST':

            if section == 'personal':
                request.user.first_name = request.POST.get(
                    'first_name', ''
                ).strip()

                request.user.last_name = request.POST.get(
                    'last_name', ''
                ).strip()

                email = request.POST.get('email', '').strip()

                try:
                    validate_email(email)
                except ValidationError:
                    messages.error(request, 'Укажите корректный E-mail.')
                else:
                    request.user.email = email

                    request.user.save(update_fields=[
                        'first_name',
                        'last_name',
                        'email'
                    ])

                    messages.success(request, 'Данные сохранены.')

                    return redirect(request.path + '?section=personal')

            elif section == 'password':
                password_form = PasswordChangeForm(
                    request.user,
                    request.POST
                )

                if password_form.is_valid():
                    user = password_form.save()

                    update_session_auth_hash(request, user)

                    messages.success(request, 'Пароль успешно изменён.')

                    return redirect(request.path + '?section=password')

    return render(request, 'account.html', {
        'section': section,
        'orders': orders,
        'favorites': favorites,
        'password_form': password_form,
    })


@require_POST
def favorite_toggle(request, product_id):
    if not request.user.is_authenticated:
        return redirect('account')

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        favorite.delete()

    if request.POST.get('source') == 'account':
        return redirect('account_favorites')

    return redirect('product_detail', slug=product.slug)


def account_favorites(request):
    from django.urls import reverse

    return redirect(reverse('account') + '?section=favorites')

@require_POST
def account_logout(request):
    django_logout(request)

    return redirect('/#auth_login')


@require_POST
def account_login(request):
    form = AuthenticationForm(request, data=request.POST)

    if form.is_valid():
        django_login(request, form.get_user())

        if request.POST.get('remember'):
            request.session.set_expiry(1209600)
        else:
            request.session.set_expiry(0)

        return redirect('account')

    messages.error(
        request,
        'Неверное имя пользователя или пароль.',
        extra_tags='auth_login'
    )

    return redirect('/#auth_login')


@require_POST
def account_register(request):
    form = UserCreationForm(request.POST)
    email = request.POST.get('email', '').strip()

    User = get_user_model()

    try:
        validate_email(email)
    except ValidationError:
        messages.error(
            request,
            'Укажите корректный E-mail.',
            extra_tags='auth_register'
        )
        return redirect('/#auth_register')

    if len(email) > 254:
        messages.error(
            request,
            'E-mail слишком длинный.',
            extra_tags='auth_register'
        )
        return redirect('/#auth_register')

    if User.objects.filter(email__iexact=email).exists():
        messages.error(
            request,
            'Этот E-mail уже зарегистрирован.',
            extra_tags='auth_register'
        )
        return redirect('/#auth_register')

    if form.is_valid():
        user = form.save(commit=False)
        user.email = email
        user.save()

        django_login(
            request,
            user,
            backend='django.contrib.auth.backends.ModelBackend'
        )

        return redirect('account')

    for errors in form.errors.values():
        for error in errors:
            messages.error(
                request,
                error,
                extra_tags='auth_register'
            )

    return redirect('/#auth_register')

def search(request):

    query = request.GET.get('q', '').strip()

    products = Product.objects.none()

    if query:

        words = query.casefold().split()

        all_products = Product.objects.filter(
            is_active=True,
            category__is_active=True
        ).select_related('brand', 'category').prefetch_related('images')

        product_ids = []

        for product in all_products:

            search_text = ' '.join([
                product.name or '',
                product.brand.name if product.brand else '',
                product.category.name if product.category else '',
                product.description or '',
                product.short_description or '',
                str(product.sku or '')
            ]).casefold()
        

            if all(word in search_text for word in words):

                product_ids.append(product.id)

        products = all_products.filter(
            id__in=product_ids
        ).order_by('-created_at')

    context = {
        'query': query,
        'products': products,
        'products_count': products.count(),
    }

    return render(request, 'search.html', context)
