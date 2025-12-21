from django.core.validators import FileExtensionValidator
from django.db import models

from apps.common.models import BaseModel
from apps.common.utils.files import unique_image_path
from apps.common.utils.validators import validate_image_size


class CarPhoto(BaseModel):
    car = models.ForeignKey(
        "cars.Car",
        on_delete=models.CASCADE,
        related_name="photos"
    )
    photo = models.ImageField(
        upload_to=unique_image_path,
        validators=[
            FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp"]),
            validate_image_size,
        ]
    )
    is_primary = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "Cars_Photo"
        verbose_name = "Car Photo"
        verbose_name_plural = "Car Photos"
        ordering = ["order", "created_at"]

    def __str__(self):
        return f"Photo for {self.car}"

    def save(self, *args, **kwargs):
        # Ensure only one primary photo per car
        if self.is_primary:
            CarPhoto.objects.filter(car=self.car, is_primary=True).exclude(
                pk=self.pk
            ).update(is_primary=False)
        super().save(*args, **kwargs)

