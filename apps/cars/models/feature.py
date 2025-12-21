from django.db import models

from apps.common.models import BaseModel


class CarFeature(BaseModel):
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    is_builtin = models.BooleanField(default=True)  # True for system features, False for user-created
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = "Cars_Feature"
        verbose_name = "Car Feature"
        verbose_name_plural = "Car Features"
        ordering = ["name"]

    def __str__(self):
        return self.name

