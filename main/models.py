from django.db import models
from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.urls import reverse


class Category(models.Model):

    name = models.CharField(verbose_name="Название", max_length=100)
    slug = models.SlugField(verbose_name="URL", unique=True)
    description = models.TextField(verbose_name="Описание", blank=True)
    image = models.ImageField(verbose_name="Изображение", upload_to="categories/", blank=True)
    order = models.PositiveIntegerField(verbose_name="Порядок", default=0)
    is_active = models.BooleanField(verbose_name="Показывать", default=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("category", kwargs={"slug": self.slug})

class Brand(models.Model):
    name = models.CharField(verbose_name="Название", max_length=100)
    slug = models.SlugField(verbose_name="URL", unique=True)
    logo = models.ImageField(verbose_name="Логотип", upload_to="brands/", blank=True)

    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):

    class BrakeType(models.TextChoices):
        DISC_HYDRAULIC = "disc_hydraulic", "Дисковые гидравлические"
        DISC_MECHANICAL = "disc_mechanical", "Дисковые механические"
        RIM = "rim", "Ободные (V-brake)"

    class FrameMaterial(models.TextChoices):
        ALUMINUM = "aluminum", "Алюминий"
        STEEL = "steel", "Сталь"
        CARBON = "carbon", "Карбон"
        MAGNESIUM = "magnesium", "Магний"

    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT, related_name="products")
    brand = models.ForeignKey(Brand,verbose_name="Бренд",on_delete=models.SET_NULL,null=True,blank=True,related_name="products",)
    name = models.CharField(verbose_name="Название", max_length=200)
    slug = models.SlugField(verbose_name="URL", unique=True)
    sku = models.CharField(verbose_name="Артикул", max_length=50, unique=True, blank=True, null=True)
    short_description = models.CharField(verbose_name="Краткое описание", max_length=300, blank=True)
    description = models.TextField(verbose_name="Описание", blank=True)
    price = models.DecimalField(verbose_name="Цена", max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    old_price = models.DecimalField(verbose_name="Старая цена", max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(verbose_name="Остаток на складе", default=0)
    motor_power = models.PositiveIntegerField(verbose_name="Мощность мотора, Вт", null=True, blank=True)
    battery_capacity = models.PositiveIntegerField(verbose_name="Ёмкость батареи, Вт·ч", null=True, blank=True)
    battery_voltage = models.PositiveIntegerField(verbose_name="Напряжение батареи, В", null=True, blank=True)
    range_km = models.PositiveIntegerField(verbose_name="Запас хода, км", null=True, blank=True)
    max_speed = models.PositiveIntegerField(verbose_name="Макс. скорость, км/ч", null=True, blank=True)
    charge_time_h = models.DecimalField(verbose_name="Время зарядки, ч", max_digits=4, decimal_places=1, null=True, blank=True)
    weight_kg = models.DecimalField(verbose_name="Вес, кг", max_digits=5, decimal_places=1, null=True, blank=True)
    max_load_kg = models.PositiveIntegerField(verbose_name="Макс. нагрузка, кг", null=True, blank=True)
    wheel_size = models.DecimalField("Диаметр колёс, дюймы", max_digits=4, decimal_places=1, null=True, blank=True)
    frame_material = models.CharField(verbose_name="Материал рамы", max_length=20, choices=FrameMaterial.choices, blank=True)
    brake_type = models.CharField(verbose_name="Тип тормозов", max_length=20, choices=BrakeType.choices, blank=True)
    gears = models.PositiveSmallIntegerField(verbose_name="Количество скоростей", null=True, blank=True)
    is_foldable = models.BooleanField(verbose_name="Складной", default=False)
    warranty_months = models.PositiveSmallIntegerField(verbose_name="Гарантия, мес.", default=12)
    is_active = models.BooleanField(verbose_name="Показывать на сайте", default=True)
    is_featured = models.BooleanField(verbose_name="Хит / на главной", default=False)
    is_new = models.BooleanField(verbose_name="Новинка", default=False)
    created_at = models.DateTimeField(verbose_name="Создан", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="Обновлён", auto_now=True)

    class Meta:
        verbose_name = "Электровелосипед"
        verbose_name_plural = "Электровелосипеды"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["is_active", "category"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("product_detail", kwargs={"slug": self.slug})

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int((1 - self.price / self.old_price) * 100)
        return 0

    @property
    def main_image(self):
        image = self.images.filter(is_main=True).first() or self.images.first()
        if image:
            return image.image
        else:
            return None

    @property
    def average_rating(self):
        return self.reviews.filter(is_published=True).aggregate(avg=models.Avg("rating"))["avg"]


class ProductImage(models.Model):
    product = models.ForeignKey(Product, verbose_name="Товар", on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(verbose_name="Фото", upload_to="products/")
    alt = models.CharField(verbose_name="Alt-текст", max_length=200, blank=True)
    is_main = models.BooleanField(verbose_name="Главное фото", default=False)
    order = models.PositiveIntegerField(verbose_name="Порядок", default=0)

    class Meta:
        verbose_name = "Фото товара"
        verbose_name_plural = "Фото товара"
        ordering = ["-is_main", "order"]

    def __str__(self):
        return f"{self.product.name} — фото {self.pk}"


class ProductSpec(models.Model):

    product = models.ForeignKey(Product, verbose_name="Товар", on_delete=models.CASCADE, related_name="extra_specs")
    name = models.CharField(verbose_name="Параметр", max_length=100)
    value = models.CharField(verbose_name="Значение", max_length=200)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Доп. характеристика"
        verbose_name_plural = "Доп. характеристики"
        ordering = ["order"]

    def __str__(self):
        return f"{self.name}: {self.value}"


class Review(models.Model):
    product = models.ForeignKey(Product, verbose_name="Товар", on_delete=models.CASCADE, related_name="reviews")
    author_name = models.CharField(verbose_name="Имя", max_length=100)
    rating = models.PositiveSmallIntegerField(verbose_name="Оценка", validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField(verbose_name="Отзыв")
    is_published = models.BooleanField(verbose_name="Опубликован", default=False)
    created_at = models.DateTimeField(verbose_name="Дата", auto_now_add=True)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author_name} — {self.product.name} ({self.rating}/5)"


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новый"
        CONFIRMED = "confirmed", "Подтверждён"
        SHIPPED = "shipped", "Отправлен"
        DONE = "done", "Выполнен"
        CANCELED = "canceled", "Отменён"

    class Delivery(models.TextChoices):
        PICKUP = "pickup", "Самовывоз"
        COURIER = "courier", "Курьер"

    class Payment(models.TextChoices):
        CASH = "cash", "Наличными"
        CARD = "card", "Картой"
        ONLINE = "online", "Онлайн"

    customer_name = models.CharField(verbose_name="Имя", max_length=150)
    phone = models.CharField(verbose_name="Телефон", max_length=30)
    email = models.EmailField(verbose_name="Email", blank=True)
    delivery_method = models.CharField(verbose_name="Доставка", max_length=10, choices=Delivery.choices, default=Delivery.PICKUP)
    address = models.CharField(verbose_name="Адрес", max_length=300, blank=True)
    payment_method = models.CharField(verbose_name="Оплата", max_length=10, choices=Payment.choices, default=Payment.CASH)
    comment = models.TextField(verbose_name="Комментарий", blank=True)
    status = models.CharField(verbose_name="Статус", max_length=10, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(verbose_name="Создан", auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.pk} — {self.customer_name}"

    @property
    def total(self):
        total_price = Decimal("0")

        for item in self.items.all():
            total_price = total_price + item.subtotal

        return total_price


class OrderItem(models.Model):
    order = models.ForeignKey(Order, verbose_name="Заказ", on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, verbose_name="Товар", on_delete=models.PROTECT, related_name="order_items")
    price = models.DecimalField(verbose_name="Цена на момент заказа", max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(verbose_name="Количество", default=1)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity

class CallbackRequest(models.Model):
    email = models.EmailField(verbose_name="Email", blank=True)
    company = models.CharField(verbose_name="Компания", max_length=200, blank=True)
    name = models.CharField(verbose_name="Имя", max_length=100)
    phone = models.CharField(verbose_name="Телефон", max_length=30)
    message = models.TextField(verbose_name="Сообщение", blank=True)
    product = models.ForeignKey(Product,verbose_name="Товар",on_delete=models.SET_NULL,null=True,blank=True,related_name="callback_requests",)
    is_processed = models.BooleanField("Обработана", default=False)
    created_at = models.DateTimeField("Дата", auto_now_add=True)

    class Meta:
        verbose_name = "Заявка на звонок"
        verbose_name_plural = "Заявки на звонок"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.phone}"

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
            verbose_name = "Карта"
            verbose_name_plural = "Карты"

    def __str__(self):
        return f"Корзина {self.user.username}"

    @property
    def total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal("0"))

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['cart', 'product'], name='unique_cart_product')
        ]

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"

    @property
    def subtotal(self):
        return self.product.price * self.quantity

class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorites')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], name='unique_favorite_product')
        ]
        verbose_name = "Избранный"
        verbose_name_plural = "Избранные"

    def __str__(self):
        return f"{self.user.username} — {self.product.name}"

class Comparison(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comparisons')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='comparisons')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], name='unique_comparison_product')
        ]
        verbose_name = "сравнение"
        verbose_name_plural = "сравнение"
    def __str__(self):
        return f"{self.user.username} — {self.product.name}"

class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"

    def __str__(self):
        return self.email

class Article(models.Model):
    title = models.CharField(verbose_name="Заголовок", max_length=255)
    image = models.ImageField(verbose_name="Изображение", upload_to="articles/")
    text = models.TextField(verbose_name="Содержание")
    is_published = models.BooleanField(verbose_name="Опубликован", default=False)
    created_at = models.DateTimeField(verbose_name="Дата", auto_now_add=True)

    class Meta:
        verbose_name = "Обзор"
        verbose_name_plural = "Обзоры"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title



class BrandWarranty(models.Model):
    brand = models.OneToOneField(Brand,verbose_name="Бренд",on_delete=models.CASCADE,related_name="warranty")
    warranty_months = models.PositiveSmallIntegerField(verbose_name="Гарантия, мес.",null=True,blank=True)
    additional_warranty = models.CharField(verbose_name="Дополнительная гарантия",max_length=255,blank=True)
    description = models.TextField(verbose_name="Условия гарантии",blank=True)
    order = models.PositiveIntegerField(verbose_name="Порядок",default=0)
    is_active = models.BooleanField(verbose_name="Показывать",default=True)

    class Meta:
        verbose_name = "Гарантия бренда"
        verbose_name_plural = "Гарантии брендов"
        ordering = ["order", "brand__name"]

    def __str__(self):
        return self.brand.name
