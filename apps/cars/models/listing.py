from django.db import models

from apps.common.models import BaseModel
from apps.users.models import User


class ListingStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    SOLD = "sold", "Sold"
    DISABLED = "disabled", "Disabled"


class Listing(BaseModel):
    car = models.OneToOneField(
        "cars.Car",
        on_delete=models.CASCADE,
        related_name="listing"
    )
    status = models.CharField(
        max_length=20,
        choices=ListingStatus.choices,
        default=ListingStatus.DRAFT
    )
    published_at = models.DateTimeField(null=True, blank=True)
    sold_at = models.DateTimeField(null=True, blank=True)
    
    # Contact information (can override user profile)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    
    # Seller (owner of the listing)
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="listings"
    )

    class Meta:
        db_table = "Cars_Listing"
        verbose_name = "Listing"
        verbose_name_plural = "Listings"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["seller"]),
            models.Index(fields=["published_at"]),
        ]

    def __str__(self):
        return f"Listing for {self.car} - {self.status}"

    def save(self, *args, **kwargs):
        if self.status == ListingStatus.PUBLISHED and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        if self.status == ListingStatus.SOLD and not self.sold_at:
            from django.utils import timezone
            self.sold_at = timezone.now()
        super().save(*args, **kwargs)

