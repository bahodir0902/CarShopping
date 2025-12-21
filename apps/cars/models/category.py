from django.db import models

from apps.common.models import BaseModel


class CarCategory(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, null=True)  # For icon class or emoji

    class Meta:
        db_table = "Cars_Category"
        verbose_name = "Car Category"
        verbose_name_plural = "Car Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name

