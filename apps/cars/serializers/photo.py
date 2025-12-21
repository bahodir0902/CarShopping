from rest_framework import serializers

from apps.cars.models import CarPhoto


class CarPhotoSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = CarPhoto
        fields = ["id", "photo", "photo_url", "is_primary", "order", "created_at"]
        read_only_fields = ["id", "created_at"]

    def get_photo_url(self, obj):
        if obj.photo:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.photo.url)
            return obj.photo.url
        return None


class CarPhotoCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarPhoto
        fields = ["photo", "is_primary", "order"]

