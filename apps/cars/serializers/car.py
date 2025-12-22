# apps/cars/serializers/car.py
from rest_framework import serializers

from apps.cars.models import Car, CarCategory, CarFeature
from apps.cars.serializers import CarCategorySerializer
from apps.cars.serializers.photo import CarPhotoSerializer
from apps.cars.serializers.feature import CarFeatureSerializer


class CarListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    category = serializers.StringRelatedField()
    primary_photo = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    seller_id = serializers.IntegerField(source="seller.id", read_only=True)
    is_favourited = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            "id",
            "make",
            "model",
            "year",
            "category",
            "condition",
            "price",
            "currency",
            "mileage",
            "fuel_type",
            "transmission",
            "primary_photo",
            "seller_name",
            'seller_id',
            "is_favourited",
            "views_count",
            "created_at",
        ]

    def get_primary_photo(self, obj):
        primary = obj.photos.filter(is_primary=True).first()
        if primary:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(primary.photo.url)
            return primary.photo.url
        # Fallback to first photo
        first_photo = obj.photos.first()
        if first_photo:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(first_photo.photo.url)
            return first_photo.photo.url
        return None

    def get_seller_name(self, obj):
        return f"{obj.seller.first_name} {obj.seller.last_name}".strip()

    def get_is_favourited(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favourited_by.filter(user=request.user).exists()
        return False


class CarDetailSerializer(serializers.ModelSerializer):
    """Full serializer for detail views"""
    category = CarCategorySerializer(read_only=True)
    photos = CarPhotoSerializer(many=True, read_only=True)
    features = CarFeatureSerializer(many=True, read_only=True)
    seller_name = serializers.SerializerMethodField()
    seller_id = serializers.IntegerField(source="seller.id", read_only=True)
    seller_email = serializers.SerializerMethodField()
    seller_phone = serializers.SerializerMethodField()
    is_favourited = serializers.SerializerMethodField()
    listing_status = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            "id",
            "make",
            "model",
            "year",
            "category",
            "condition",
            "price",
            "currency",
            "description",
            "mileage",
            "fuel_type",
            "transmission",
            "drive_type",
            "engine_size",
            "horsepower",
            "torque",
            "cylinders",
            "seats",
            "doors",
            "color",
            "vin",
            "registration_number",
            "features",
            "photos",
            "seller_name",
            'seller_id',
            "seller_email",
            "seller_phone",
            "is_favourited",
            "listing_status",
            "views_count",
            "is_featured",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "views_count", "created_at", "updated_at"]

    def get_seller_name(self, obj):
        return f"{obj.seller.first_name} {obj.seller.last_name}".strip()

    def get_seller_email(self, obj):
        # Get email from listing contact or user profile
        if hasattr(obj, "listing") and obj.listing.contact_email:
            return obj.listing.contact_email
        return obj.seller.email

    def get_seller_phone(self, obj):
        # Get phone from listing contact or user profile
        if hasattr(obj, "listing") and obj.listing.contact_phone:
            return obj.listing.contact_phone
        if hasattr(obj.seller, "profile") and obj.seller.profile.phone_number:
            return obj.seller.profile.phone_number
        return None

    def get_is_favourited(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.favourited_by.filter(user=request.user).exists()
        return False

    def get_listing_status(self, obj):
        if hasattr(obj, "listing"):
            return obj.listing.status
        return None


class CarCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating cars"""
    photos = serializers.ListField(
        child=serializers.ImageField(),
        required=False,
        allow_empty=True
    )
    feature_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True
    )
    custom_features = serializers.ListField(
        child=serializers.CharField(max_length=200),
        required=False,
        allow_empty=True
    )
    contact_phone = serializers.CharField()
    contact_email = serializers.CharField(required=False)

    class Meta:
        model = Car
        fields = [
            "make",
            "model",
            "year",
            "category",
            "condition",
            "price",
            "currency",
            "description",
            "mileage",
            "fuel_type",
            "transmission",
            "drive_type",
            "engine_size",
            "horsepower",
            "torque",
            "cylinders",
            "seats",
            "doors",
            "color",
            "vin",
            "registration_number",
            "feature_ids",
            "custom_features",
            "photos",
            "contact_phone",
            "contact_email",
        ]
        extra_kwargs = {
            "category": {"required": True},
            "make": {"required": True},
            "model": {"required": True},
            "year": {"required": True},
            "price": {"required": True},
            "description": {"required": True},
            "mileage": {"required": True},
            'photos': {'write_only': True},
            'feature_ids': {'write_only': True},
            'custom_features': {'write_only': True},
            'contact_phone': {'write_only': True},
            'contact_email': {'write_only': True},
        }

    def create(self, validated_data):
        photos_data = validated_data.pop("photos", [])
        feature_ids = validated_data.pop("feature_ids", [])
        custom_features = validated_data.pop("custom_features", [])
        contact_phone = validated_data.pop("contact_phone", None)
        contact_email = validated_data.pop("contact_email", None)

        # Set seller from request user
        validated_data["seller"] = self.context["request"].user

        # Create car
        car = Car.objects.create(**validated_data)

        # Add features
        if feature_ids:
            features = CarFeature.objects.filter(id__in=feature_ids)
            car.features.set(features)

        # Create custom features
        if custom_features:
            from django.utils.text import slugify
            for feature_name in custom_features:
                feature, created = CarFeature.objects.get_or_create(
                    name=feature_name.strip(),
                    defaults={
                        "slug": slugify(feature_name.strip()),
                        "is_builtin": False,
                    }
                )
                car.features.add(feature)

        # Create photos
        from apps.cars.models import CarPhoto
        for index, photo_data in enumerate(photos_data):
            CarPhoto.objects.create(
                car=car,
                photo=photo_data,
                is_primary=(index == 0),
                order=index
            )

        # Create listing
        from apps.cars.models import Listing
        Listing.objects.create(
            car=car,
            seller=self.context["request"].user,
            status="draft",
            contact_phone=contact_phone,
            contact_email=contact_email,
        )

        return car


class CarUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating cars"""
    photos = serializers.ListField(
        child=serializers.ImageField(),
        required=False,
        allow_empty=True
    )
    feature_ids = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        allow_empty=True
    )
    custom_features = serializers.ListField(
        child=serializers.CharField(max_length=200),
        required=False,
        allow_empty=True
    )

    class Meta:
        model = Car
        fields = [
            "make",
            "model",
            "year",
            "category",
            "condition",
            "price",
            "currency",
            "description",
            "mileage",
            "fuel_type",
            "transmission",
            "drive_type",
            "engine_size",
            "horsepower",
            "torque",
            "cylinders",
            "seats",
            "doors",
            "color",
            "vin",
            "registration_number",
            "feature_ids",
            "custom_features",
            "photos",
        ]
        extra_kwargs = {
            'photos': {'write_only': True},
            'feature_ids': {'write_only': True},
            'custom_features': {'write_only': True},
        }

    def update(self, instance, validated_data):
        photos_data = validated_data.pop("photos", None)
        feature_ids = validated_data.pop("feature_ids", None)
        custom_features = validated_data.pop("custom_features", None)

        # Update car fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update features if provided
        if feature_ids is not None:
            features = CarFeature.objects.filter(id__in=feature_ids)
            instance.features.set(features)

        # Add custom features if provided
        if custom_features:
            from django.utils.text import slugify
            for feature_name in custom_features:
                feature, created = CarFeature.objects.get_or_create(
                    name=feature_name.strip(),
                    defaults={
                        "slug": slugify(feature_name.strip()),
                        "is_builtin": False,
                    }
                )
                instance.features.add(feature)

        # Add new photos if provided
        if photos_data is not None:
            from apps.cars.models import CarPhoto
            existing_count = instance.photos.count()
            for index, photo_data in enumerate(photos_data):
                CarPhoto.objects.create(
                    car=instance,
                    photo=photo_data,
                    is_primary=(existing_count == 0 and index == 0),
                    order=existing_count + index
                )

        return instance