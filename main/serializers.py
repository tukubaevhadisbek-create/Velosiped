from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import (Brand,CallbackRequest,Cart,CartItem,Category,Comparison,Favorite,Order,OrderItem,Product,ProductImage,ProductSpec,Review,)
COMPARISON_LIMIT = 4

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = '__all__'


class ProductSpecSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSpec
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    extra_specs = ProductSpecSerializer(many=True, read_only=True)
    main_image = serializers.SerializerMethodField()
    in_stock = serializers.BooleanField(read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = '__all__'

    def get_main_image(self, obj):
        image = obj.main_image
        if not image:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(image.url) if request else image.url

    def get_average_rating(self, obj):
        rating = obj.average_rating
        return round(rating, 1) if rating is not None else None


class ProductShortSerializer(serializers.ModelSerializer):
    main_image = serializers.SerializerMethodField()
    in_stock = serializers.BooleanField(read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'price', 'old_price', 'stock', 'in_stock',
            'discount_percent', 'main_image',
        ]

    def get_main_image(self, obj):
        image = obj.main_image
        if not image:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(image.url) if request else image.url


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
        read_only_fields = ['is_published', 'created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = OrderItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'


class CheckoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = [
            'customer_name', 'phone', 'email', 'delivery_method',
            'address', 'payment_method', 'comment',
        ]

    def validate(self, attrs):
        if attrs.get('delivery_method') == Order.Delivery.COURIER and not attrs.get('address'):
            raise serializers.ValidationError({'address': 'Для доставки курьером укажите адрес.'})
        return attrs


class CallbackRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = CallbackRequest
        fields = '__all__'
        read_only_fields = ['is_processed', 'created_at']

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True, category__is_active=True),
    )
    product_detail = ProductShortSerializer(source='product', read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_detail', 'quantity', 'subtotal']
        validators = []

    def validate(self, attrs):
        user = self.context['request'].user
        product = attrs.get('product') or (self.instance.product if self.instance else None)
        quantity = attrs.get('quantity', self.instance.quantity if self.instance else 1)

        total = quantity
        if self.instance is None:
            existing = CartItem.objects.filter(cart__user=user, product=product).first()
            if existing:
                total += existing.quantity

        if product.stock < total:
            raise serializers.ValidationError(
                {'quantity': f'В наличии только {product.stock} шт.'}
            )
        return attrs

    def create(self, validated_data):
        cart = validated_data['cart']
        product = validated_data['product']
        quantity = validated_data.get('quantity', 1)

        item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={'quantity': quantity},
        )
        if not created:
            item.quantity += quantity
            item.save(update_fields=['quantity'])
        return item

    def update(self, instance, validated_data):
        validated_data.pop('product', None)
        return super().update(instance, validated_data)


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'items_count', 'total']

    def get_items_count(self, obj):
        return sum(item.quantity for item in obj.items.all())


class FavoriteSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True, category__is_active=True),
    )
    product_detail = ProductShortSerializer(source='product', read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'product', 'product_detail', 'created_at']
        read_only_fields = ['created_at']
        validators = []

    def validate_product(self, product):
        user = self.context['request'].user
        if Favorite.objects.filter(user=user, product=product).exists():
            raise serializers.ValidationError('Товар уже в избранном.')
        return product


class ComparisonSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True, category__is_active=True),
    )
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = Comparison
        fields = ['id', 'product', 'product_detail', 'created_at']
        read_only_fields = ['created_at']
        validators = []

    def validate_product(self, product):
        user = self.context['request'].user
        qs = Comparison.objects.filter(user=user)
        if qs.filter(product=product).exists():
            raise serializers.ValidationError('Товар уже добавлен к сравнению.')
        if qs.count() >= COMPARISON_LIMIT:
            raise serializers.ValidationError(
                f'К сравнению можно добавить не более {COMPARISON_LIMIT} товаров.'
            )
        return product


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id', 'username']


class Register(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Пользователь с таким email уже существует.')
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )


class LoginSerialiser(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(
            username=data['username'],
            password=data['password'],
        )
        if user is None:
            raise serializers.ValidationError('Invalid password or username')

        data['user'] = user
        return data
