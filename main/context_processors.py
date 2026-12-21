from .models import Category


def bike_menu(request):
    categories = Category.objects.filter(
        is_active=True
    ).order_by('order', 'name')

    return {
        'bike_categories': categories.filter(
            name__icontains='велосипед'
        ).exclude(
            slug__startswith='trade-in'
        ),

        'trade_categories': categories.filter(
            slug__startswith='trade-in'
        ),

        'parts_categories': categories.filter(
            slug__startswith='parts'
        ),

        'equipment_categories': categories.filter(
            slug__startswith='ekipirovka'
        ),

        'accessories_categories': categories.filter(
            slug__startswith='accessories'
        ),

        'trainers_categories': categories.filter(
            slug__startswith='trainers'
        ),
    }
from .models import Category, Favorite


def bike_menu(request):
    categories = Category.objects.filter(
        is_active=True
    ).order_by('order', 'name')

    return {
        'bike_categories': categories.filter(
            name__icontains='велосипед'
        ).exclude(
            slug__startswith='trade-in'
        ),

        'trade_categories': categories.filter(
            slug__startswith='trade-in'
        ),

        'parts_categories': categories.filter(
            slug__startswith='parts'
        ),

        'equipment_categories': categories.filter(
            slug__startswith='ekipirovka'
        ),

        'accessories_categories': categories.filter(
            slug__startswith='accessories'
        ),

        'trainers_categories': categories.filter(
            slug__startswith='trainers'
        ),
    }


def favorite_context(request):
    favorite_ids = []

    if request.user.is_authenticated:
        favorite_ids = list(
            Favorite.objects.filter(
                user=request.user,
                product__is_active=True
            ).values_list('product_id', flat=True)
        )

    return {
        'favorite_ids': favorite_ids,
        'favorite_count': len(favorite_ids)
    }