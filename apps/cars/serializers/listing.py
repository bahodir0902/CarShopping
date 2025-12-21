from rest_framework import serializers

from apps.cars.models import Listing, ListingStatus
from apps.cars.serializers.car import CarListSerializer


class ListingSerializer(serializers.ModelSerializer):
    car = CarListSerializer(read_only=True)

    class Meta:
        model = Listing
        fields = [
            "id",
            "car",
            "status",
            "published_at",
            "sold_at",
            "contact_phone",
            "contact_email",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "published_at", "sold_at", "created_at", "updated_at"]


class ListingStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=ListingStatus.choices)

    def update(self, instance, validated_data):
        instance.status = validated_data["status"]
        instance.save()
        return instance


class ListingContactUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Listing
        fields = ["contact_phone", "contact_email"]

