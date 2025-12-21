from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.cars.models import (
    Car,
    CarCategory,
    CarFeature,
    CarPhoto,
    Listing,
    Favourite,
)


@admin.register(CarCategory)
class CarCategoryAdmin(ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(CarFeature)
class CarFeatureAdmin(ModelAdmin):
    list_display = ["name", "slug", "is_builtin", "created_at"]
    list_filter = ["is_builtin"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


class CarPhotoInline(admin.TabularInline):
    model = CarPhoto
    extra = 1
    fields = ["photo", "is_primary", "order"]


@admin.register(Car)
class CarAdmin(ModelAdmin):
    list_display = [
        "make",
        "model",
        "year",
        "price",
        "condition",
        "seller",
        "views_count",
        "created_at",
    ]
    list_filter = [
        "make",
        "condition",
        "fuel_type",
        "transmission",
        "category",
        "year",
    ]
    search_fields = ["make", "model", "description"]
    readonly_fields = ["views_count", "created_at", "updated_at"]
    inlines = [CarPhotoInline]
    fieldsets = (
        ("Basic Information", {
            "fields": ("make", "model", "year", "category", "condition", "seller")
        }),
        ("Pricing", {
            "fields": ("price", "currency")
        }),
        ("Description", {
            "fields": ("description",)
        }),
        ("Technical Specifications", {
            "fields": (
                "mileage",
                "fuel_type",
                "transmission",
                "drive_type",
                "engine_size",
                "horsepower",
                "torque",
                "cylinders",
            )
        }),
        ("Dimensions", {
            "fields": ("seats", "doors", "color")
        }),
        ("Additional", {
            "fields": ("vin", "registration_number", "features", "is_featured", "views_count")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at")
        }),
    )


@admin.register(Listing)
class ListingAdmin(ModelAdmin):
    list_display = ["car", "status", "seller", "published_at", "created_at"]
    list_filter = ["status", "published_at"]
    search_fields = ["car__make", "car__model", "seller__email"]
    readonly_fields = ["published_at", "sold_at", "created_at", "updated_at"]


@admin.register(Favourite)
class FavouriteAdmin(ModelAdmin):
    list_display = ["user", "car", "created_at"]
    list_filter = ["created_at"]
    search_fields = ["user__email", "car__make", "car__model"]
