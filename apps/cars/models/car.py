from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from apps.common.models import BaseModel
from apps.common.utils.files import unique_image_path
from apps.common.utils.validators import validate_image_size
from apps.users.models import User


class FuelType(models.TextChoices):
    GASOLINE = "gasoline", "Gasoline"
    DIESEL = "diesel", "Diesel"
    ELECTRIC = "electric", "Electric"
    HYBRID = "hybrid", "Hybrid"
    PLUGIN_HYBRID = "plugin_hybrid", "Plugin Hybrid"
    CNG = "cng", "CNG"
    LPG = "lpg", "LPG"


class TransmissionType(models.TextChoices):
    MANUAL = "manual", "Manual"
    AUTOMATIC = "automatic", "Automatic"
    CVT = "cvt", "CVT"
    SEMI_AUTOMATIC = "semi_automatic", "Semi-Automatic"


class DriveType(models.TextChoices):
    FWD = "fwd", "Front-Wheel Drive"
    RWD = "rwd", "Rear-Wheel Drive"
    AWD = "awd", "All-Wheel Drive"
    FOUR_WD = "4wd", "4-Wheel Drive"


class Condition(models.TextChoices):
    EXCELLENT = "excellent", "Excellent"
    VERY_GOOD = "very_good", "Very Good"
    GOOD = "good", "Good"
    FAIR = "fair", "Fair"
    POOR = "poor", "Poor"


class Car(BaseModel):
    # Basic Information
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.IntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    category = models.ForeignKey(
        "cars.CarCategory",
        on_delete=models.PROTECT,
        related_name="cars"
    )
    condition = models.CharField(
        max_length=20,
        choices=Condition.choices,
        default=Condition.GOOD
    )
    
    # Pricing
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(max_length=3, default="USD")
    
    # Description
    description = models.TextField()
    
    # Technical Specifications
    mileage = models.PositiveIntegerField(help_text="Mileage in kilometers")
    fuel_type = models.CharField(
        max_length=20,
        choices=FuelType.choices,
        default=FuelType.GASOLINE
    )
    transmission = models.CharField(
        max_length=20,
        choices=TransmissionType.choices,
        default=TransmissionType.MANUAL
    )
    drive_type = models.CharField(
        max_length=10,
        choices=DriveType.choices,
        default=DriveType.FWD
    )
    
    # Engine Specifications
    engine_size = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Engine size in liters"
    )
    horsepower = models.PositiveIntegerField(null=True, blank=True)
    torque = models.PositiveIntegerField(null=True, blank=True, help_text="Torque in Nm")
    cylinders = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(2), MaxValueValidator(16)]
    )
    
    # Dimensions and Weight
    seats = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(2), MaxValueValidator(50)]
    )
    doors = models.PositiveSmallIntegerField(
        default=4,
        validators=[MinValueValidator(2), MaxValueValidator(6)]
    )
    color = models.CharField(max_length=50, blank=True, null=True)
    
    # Additional Info
    vin = models.CharField(max_length=17, blank=True, null=True, unique=True)
    registration_number = models.CharField(max_length=20, blank=True, null=True)
    
    # Features (Many-to-Many)
    features = models.ManyToManyField(
        "cars.CarFeature",
        related_name="cars",
        blank=True
    )
    
    # Owner/Seller
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="cars"
    )
    
    # Metadata
    views_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)

    class Meta:
        db_table = "Cars_Car"
        verbose_name = "Car"
        verbose_name_plural = "Cars"
        indexes = [
            models.Index(fields=["make", "model"]),
            models.Index(fields=["year"]),
            models.Index(fields=["price"]),
            models.Index(fields=["mileage"]),
            models.Index(fields=["fuel_type"]),
            models.Index(fields=["condition"]),
            models.Index(fields=["category"]),
            models.Index(fields=["seller"]),
        ]

    def __str__(self):
        return f"{self.year} {self.make} {self.model}"

