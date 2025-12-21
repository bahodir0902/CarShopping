from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.cars.views import (
    CarViewSet,
    CarCategoryViewSet,
    CarFeatureViewSet,
    ListingViewSet,
    FavouriteViewSet,
)

router = DefaultRouter()
router.register("cars", CarViewSet, basename="cars")
router.register("categories", CarCategoryViewSet, basename="categories")
router.register("features", CarFeatureViewSet, basename="features")
router.register("listings", ListingViewSet, basename="listings")
router.register("favourites", FavouriteViewSet, basename="favourites")

urlpatterns = [
    path("", include(router.urls)),
]

