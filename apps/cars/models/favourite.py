from django.db import models

from apps.common.models import BaseModel
from apps.users.models import User


class Favourite(BaseModel):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="favourites"
    )
    car = models.ForeignKey(
        "cars.Car",
        on_delete=models.CASCADE,
        related_name="favourited_by"
    )

    class Meta:
        db_table = "Cars_Favourite"
        verbose_name = "Favourite"
        verbose_name_plural = "Favourites"
        unique_together = [["user", "car"]]
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["car"]),
        ]

    def __str__(self):
        return f"{self.user.email} favourited {self.car}"

