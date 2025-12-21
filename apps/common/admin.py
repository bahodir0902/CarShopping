def dashboard_callback(request, context):
    """
    Custom dashboard with statistics
    """
    from apps.cars.models import Car, Listing
    from apps.users.models import User
    from django.db.models import Count, Sum, Avg
    from datetime import timedelta
    from django.utils.timezone import now

    # Get statistics
    total_cars = Car.objects.count()
    active_listings = Listing.objects.filter(status='published').count()
    sold_listings = Listing.objects.filter(status='sold').count()
    total_users = User.objects.filter(is_active=True).count()

    # Recent activity
    recent_cars = Car.objects.order_by('-created_at')[:5]
    recent_listings = Listing.objects.order_by('-created_at')[:5]

    # This week stats
    week_ago = now() - timedelta(days=7)
    new_cars_this_week = Car.objects.filter(created_at__gte=week_ago).count()
    new_users_this_week = User.objects.filter(date_joined__gte=week_ago).count()

    # Top sellers
    top_sellers = User.objects.annotate(
        car_count=Count('cars')
    ).filter(car_count__gt=0).order_by('-car_count')[:5]

    # Popular categories
    from apps.cars.models import CarCategory
    popular_categories = CarCategory.objects.annotate(
        car_count=Count('cars')
    ).order_by('-car_count')[:5]

    context.update({
        "total_cars": total_cars,
        "active_listings": active_listings,
        "sold_listings": sold_listings,
        "total_users": total_users,
        "recent_cars": recent_cars,
        "recent_listings": recent_listings,
        "new_cars_this_week": new_cars_this_week,
        "new_users_this_week": new_users_this_week,
        "top_sellers": top_sellers,
        "popular_categories": popular_categories,
    })

    return context
