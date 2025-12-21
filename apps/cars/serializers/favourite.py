from rest_framework import serializers

from apps.cars.models import Favourite
from apps.cars.serializers.car import CarListSerializer


class FavouriteSerializer(serializers.ModelSerializer):
    car = CarListSerializer(read_only=True)

    class Meta:
        model = Favourite
        fields = ["id", "car", "created_at"]
        read_only_fields = ["id", "created_at"]


class FavouriteCreateSerializer(serializers.Serializer):
    car_id = serializers.UUIDField()

    def create(self, validated_data):
        user = self.context["request"].user
        from apps.cars.models import Car
        car = Car.objects.get(id=validated_data["car_id"])
        favourite, created = Favourite.objects.get_or_create(
            user=user,
            car=car
        )
        return favourite

