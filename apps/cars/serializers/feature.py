from rest_framework import serializers

from apps.cars.models import CarFeature


class CarFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarFeature
        fields = ["id", "name", "slug", "is_builtin", "description", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class CarFeatureCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating custom features (non-builtin)"""
    class Meta:
        model = CarFeature
        fields = ["name", "description"]
    
    def create(self, validated_data):
        validated_data["is_builtin"] = False
        # Generate slug from name
        from django.utils.text import slugify
        validated_data["slug"] = slugify(validated_data["name"])
        return super().create(validated_data)

