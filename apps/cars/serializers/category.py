from rest_framework import serializers

from apps.cars.models import CarCategory


class CarCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CarCategory
        fields = ["id", "name", "slug", "description", "icon", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

