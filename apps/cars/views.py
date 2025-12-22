# apps/cars/views.py
import logging
from django.db import models
from django.db.models import Q, F, Prefetch
from django.contrib.postgres.search import TrigramSimilarity
from django.utils import timezone, choices
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as django_filters
from apps.cars.models import (
    Car,
    CarCategory,
    CarFeature,
    CarPhoto,
    Listing,
    ListingStatus,
    Favourite,
)
from apps.cars.models.car import FuelType, TransmissionType, DriveType, Condition
from apps.cars.serializers import (
    CarCategorySerializer,
    CarFeatureSerializer,
    CarFeatureCreateSerializer,
    CarListSerializer,
    CarDetailSerializer,
    CarCreateSerializer,
    CarUpdateSerializer,
    ListingSerializer,
    ListingStatusUpdateSerializer,
    ListingContactUpdateSerializer,
    FavouriteSerializer,
    FavouriteCreateSerializer,
)

logger = logging.getLogger(__name__)


class CarFilter(django_filters.FilterSet):
    """Comprehensive filter for cars"""
    make = django_filters.CharFilter(field_name="make", lookup_expr="icontains")
    model = django_filters.CharFilter(field_name="model", lookup_expr="icontains")
    year_min = django_filters.NumberFilter(field_name="year", lookup_expr="gte")
    year_max = django_filters.NumberFilter(field_name="year", lookup_expr="lte")
    price_min = django_filters.NumberFilter(field_name="price", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price", lookup_expr="lte")
    mileage_min = django_filters.NumberFilter(field_name="mileage", lookup_expr="gte")
    mileage_max = django_filters.NumberFilter(field_name="mileage", lookup_expr="lte")
    fuel_type = django_filters.ChoiceFilter(choices=FuelType.choices)
    transmission = django_filters.ChoiceFilter(choices=TransmissionType.choices)
    drive_type = django_filters.ChoiceFilter(choices=DriveType.choices)
    condition = django_filters.ChoiceFilter(choices=Condition.choices)
    category = django_filters.UUIDFilter(field_name="category__id")
    category_slug = django_filters.CharFilter(field_name="category__slug")
    torque_min = django_filters.NumberFilter(field_name="torque", lookup_expr="gte")
    torque_max = django_filters.NumberFilter(field_name="torque", lookup_expr="lte")
    horsepower_min = django_filters.NumberFilter(field_name="horsepower", lookup_expr="gte")
    horsepower_max = django_filters.NumberFilter(field_name="horsepower", lookup_expr="lte")
    engine_size_min = django_filters.NumberFilter(field_name="engine_size", lookup_expr="gte")
    engine_size_max = django_filters.NumberFilter(field_name="engine_size", lookup_expr="lte")
    seats_min = django_filters.NumberFilter(field_name="seats", lookup_expr="gte")
    seats_max = django_filters.NumberFilter(field_name="seats", lookup_expr="lte")
    color = django_filters.CharFilter(field_name="color", lookup_expr="icontains")
    features = django_filters.UUIDFilter(field_name="features__id", distinct=True)
    seller = django_filters.UUIDFilter(field_name="seller__id")
    is_featured = django_filters.BooleanFilter()

    class Meta:
        model = Car
        fields = [
            "make",
            "model",
            "year_min",
            "year_max",
            "price_min",
            "price_max",
            "mileage_min",
            "mileage_max",
            "fuel_type",
            "transmission",
            "drive_type",
            "condition",
            "category",
            "category_slug",
            "torque_min",
            "torque_max",
            "horsepower_min",
            "horsepower_max",
            "engine_size_min",
            "engine_size_max",
            "seats_min",
            "seats_max",
            "color",
            "features",
            "seller",
            "is_featured",
        ]


@extend_schema(tags=["Cars"])
class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.select_related(
        "category", "seller", "listing"
    ).prefetch_related(
        "photos", "features"
    ).all()
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CarFilter
    search_fields = ["make", "model", "description"]
    ordering_fields = ["price", "year", "mileage", "created_at", "views_count"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return CarCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return CarUpdateSerializer
        elif self.action == "retrieve":
            return CarDetailSerializer
        return CarListSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated()]
        return [AllowAny()]

    def get_queryset(self):
        queryset = super().get_queryset()

        # Always filter by listing status
        # Only show cars with published listings (unless it's the owner)
        user = self.request.user
        if user.is_authenticated:
            # Show user's own cars regardless of status, OR published listings
            # This allows owners to see their drafts, but others only see published
            queryset = queryset.filter(
                Q(listing__status=ListingStatus.PUBLISHED) | Q(seller=user)
            ).distinct()
        else:
            # Anonymous users only see published listings
            queryset = queryset.filter(listing__status=ListingStatus.PUBLISHED).distinct()

        # Apply search with trigram similarity if search query exists
        search_query = self.request.query_params.get("search", None)
        if search_query:
            queryset = queryset.annotate(
                similarity=TrigramSimilarity("make", search_query) +
                           TrigramSimilarity("model", search_query) +
                           TrigramSimilarity("description", search_query)
            ).filter(
                Q(similarity__gt=0.1) |
                Q(make__icontains=search_query) |
                Q(model__icontains=search_query) |
                Q(description__icontains=search_query)
            ).order_by("-similarity", "-created_at")

        return queryset

    def get_object(self):
        """Override to allow owners to see their own non-published listings"""
        # Use base queryset (without filtering) to get the object
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        filter_kwargs = {self.lookup_field: self.kwargs[lookup_url_kwarg]}

        # Get from base queryset (without listing status filter)
        obj = Car.objects.select_related(
            "category", "seller", "listing"
        ).prefetch_related(
            "photos", "features"
        ).get(**filter_kwargs)

        # Check permissions
        user = self.request.user

        # Owner can always see their own cars
        if user.is_authenticated and obj.seller == user:
            return obj

        # For non-owners, check if listing is published
        try:
            if obj.listing.status != ListingStatus.PUBLISHED:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("This listing is not available.")
        except Listing.DoesNotExist:
            # Car without listing - only owner can see
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("This listing is not available.")

        return obj

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()

        # Increment views count only for published listings
        try:
            if instance.listing.status == ListingStatus.PUBLISHED:
                Car.objects.filter(pk=instance.pk).update(views_count=F("views_count") + 1)
                instance.refresh_from_db()
        except Listing.DoesNotExist:
            pass

        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        car = serializer.save()
        logger.info("[CARS] Car created - car_id=%s, seller_id=%s", car.pk, request.user.pk)
        return Response(
            CarDetailSerializer(car, context={"request": request}).data,
            status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            # If 'prefetch_related' has been applied to a queryset, we need to
            # forcibly invalidate the prefetch cache on the instance.
            instance._prefetched_objects_cache = {}

        detail_serializer = CarDetailSerializer(instance, context={'request': request})
        return Response(detail_serializer.data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def toggle_favourite(self, request, pk=None):
        """Toggle favourite status for a car"""
        car = self.get_object()
        favourite, created = Favourite.objects.get_or_create(
            user=request.user,
            car=car
        )
        if not created:
            favourite.delete()
            return Response({"is_favourited": False}, status=status.HTTP_200_OK)
        return Response({"is_favourited": True}, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def my_cars(self, request):
        """Get current user's cars"""
        cars = self.queryset.filter(seller=request.user)
        page = self.paginate_queryset(cars)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(cars, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def latest(self, request):
        """Get latest published cars (for homepage)"""
        limit = int(request.query_params.get("limit", 8))
        # For latest, we want ONLY published listings (not user's drafts)
        cars = Car.objects.select_related(
            "category", "seller", "listing"
        ).prefetch_related(
            "photos", "features"
        ).filter(
            listing__status=ListingStatus.PUBLISHED,
            listing__isnull=False
        ).order_by("-created_at")[:limit]
        serializer = self.get_serializer(cars, many=True, context={"request": request})
        return Response(serializer.data)


@extend_schema(tags=["Categories"])
class CarCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CarCategory.objects.all()
    serializer_class = CarCategorySerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"


@extend_schema(tags=["Features"])
class CarFeatureViewSet(viewsets.ModelViewSet):
    queryset = CarFeature.objects.all()
    permission_classes = [AllowAny]
    filter_backends = [SearchFilter]
    search_fields = ["name"]

    def get_serializer_class(self):
        if self.action == "create":
            return CarFeatureCreateSerializer
        return CarFeatureSerializer

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated()]
        return [AllowAny()]

    @action(detail=False, methods=["get"])
    def builtin(self, request):
        """Get only built-in features"""
        features = self.queryset.filter(is_builtin=True)
        serializer = self.get_serializer(features, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Listings"])
class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.select_related("car", "seller").prefetch_related(
        "car__photos", "car__features", "car__category"
    ).all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "update_status":
            return ListingStatusUpdateSerializer
        elif self.action == "update_contact":
            return ListingContactUpdateSerializer
        return ListingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        # Users can only see their own listings
        if self.action in ["list", "retrieve", "update", "partial_update", "destroy"]:
            queryset = queryset.filter(seller=self.request.user)
        return queryset

    @action(detail=True, methods=["patch"], url_path="update-status")
    def update_status(self, request, pk=None):
        """Update listing status"""
        listing = self.get_object()
        serializer = self.get_serializer(listing, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        logger.info(
            "[LISTINGS] Listing status updated - listing_id=%s, status=%s",
            listing.pk,
            listing.status
        )
        return Response(
            ListingSerializer(listing, context={"request": request}).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["patch"], url_path="update-contact")
    def update_contact(self, request, pk=None):
        """Update listing contact information"""
        listing = self.get_object()
        serializer = self.get_serializer(listing, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            ListingSerializer(listing, context={"request": request}).data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=["get"])
    def my_listings(self, request):
        """Get current user's listings with different statuses"""
        status_filter = request.query_params.get("status", None)
        queryset = self.get_queryset()
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@extend_schema(tags=["Favourites"])
class FavouriteViewSet(viewsets.ModelViewSet):
    queryset = Favourite.objects.select_related("car", "user").prefetch_related(
        "car__photos", "car__category"
    ).all()
    serializer_class = FavouriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == "create":
            return FavouriteCreateSerializer
        return FavouriteSerializer

    def create(self, request, *args, **kwargs):
        serializer = FavouriteCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        favourite = serializer.save()
        return Response(
            FavouriteSerializer(favourite, context={"request": request}).data,
            status=status.HTTP_201_CREATED
        )

    def destroy(self, request, *args, **kwargs):
        favourite = self.get_object()
        car_id = favourite.car.id
        favourite.delete()
        return Response(
            {"message": "Removed from favourites", "car_id": car_id},
            status=status.HTTP_200_OK
        )