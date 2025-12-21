from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.db.models import Count, Q, Avg
from django.urls import reverse
from django.utils.timezone import now
from datetime import timedelta

from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.decorators import action, display

from apps.cars.models import (
    Car,
    CarCategory,
    CarFeature,
    CarPhoto,
    Listing,
    Favourite,
)
from apps.cars.models.car import Condition, FuelType


# ============================================================================
# INLINE MODELS
# ============================================================================

class CarPhotoInline(TabularInline):
    model = CarPhoto
    extra = 1
    fields = ["photo_preview", "photo", "is_primary", "order"]
    readonly_fields = ["photo_preview"]
    classes = ["collapse"]

    def photo_preview(self, obj):
        if obj and obj.photo:
            return format_html(
                '<img src="{}" style="width: 80px; height: 80px; object-fit: cover; '
                'border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                obj.photo.url
            )
        return mark_safe(
            '<div style="width: 80px; height: 80px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
            'color: white; font-size: 24px;">📷</div>'
        )

    photo_preview.short_description = "Preview"


# ============================================================================
# CAR CATEGORY ADMIN
# ============================================================================

@admin.register(CarCategory)
class CarCategoryAdmin(ModelAdmin):
    list_display = ["category_card", "car_count", "created_display"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "description"]
    list_per_page = 25

    fieldsets = (
        ("📁 Category Information", {
            "fields": ("name", "slug", "icon", "description"),
            "description": "Define category details and visual representation"
        }),
    )

    def category_card(self, obj):
        icon = obj.icon or "🚗"
        return format_html(
            '<div style="display: flex; align-items: center; gap: 12px;">'
            '<div style="width: 40px; height: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'border-radius: 10px; display: flex; align-items: center; justify-content: center; '
            'font-size: 20px; box-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);">{}</div>'
            '<div><strong style="font-size: 14px;">{}</strong><br/>'
            '<small style="color: #9ca3af;">/{}</small></div>'
            '</div>',
            icon, obj.name, obj.slug
        )

    category_card.short_description = "Category"
    category_card.admin_order_field = "name"

    def car_count(self, obj):
        count = obj.cars.count()
        color = "#10b981" if count > 10 else "#f59e0b" if count > 0 else "#9ca3af"
        return format_html(
            '<span style="background: {}20; color: {}; padding: 6px 12px; '
            'border-radius: 6px; font-weight: 600; font-size: 12px;">{} cars</span>',
            color, color, count
        )

    car_count.short_description = "Total Cars"

    def created_display(self, obj):
        return obj.created_at.strftime("%b %d, %Y")

    created_display.short_description = "Created"
    created_display.admin_order_field = "created_at"


# ============================================================================
# CAR FEATURE ADMIN
# ============================================================================

@admin.register(CarFeature)
class CarFeatureAdmin(ModelAdmin):
    list_display = ["feature_badge", "builtin_indicator", "usage_count", "created_display"]
    list_filter = ["is_builtin", "created_at"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "description"]
    list_per_page = 30

    fieldsets = (
        ("⚡ Feature Details", {
            "fields": ("name", "slug", "is_builtin", "description"),
        }),
    )

    def feature_badge(self, obj):
        return format_html(
            '<div style="display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'color: white; padding: 8px 16px; border-radius: 8px; font-weight: 600; '
            'box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);">'
            '✨ {}'
            '</div>',
            obj.name
        )

    feature_badge.short_description = "Feature"
    feature_badge.admin_order_field = "name"

    def builtin_indicator(self, obj):
        if obj.is_builtin:
            return mark_safe(
                '<span style="background: #dbeafe; color: #1e40af; padding: 4px 10px; '
                'border-radius: 6px; font-size: 11px; font-weight: 600;">🔒 System</span>'
            )
        return mark_safe(
            '<span style="background: #fef3c7; color: #92400e; padding: 4px 10px; '
            'border-radius: 6px; font-size: 11px; font-weight: 600;">👤 Custom</span>'
        )

    builtin_indicator.short_description = "Type"
    builtin_indicator.admin_order_field = "is_builtin"

    def usage_count(self, obj):
        count = obj.cars.count()
        if count > 50:
            bg, color = "#dcfce7", "#15803d"
            icon = "🔥"
        elif count > 10:
            bg, color = "#dbeafe", "#1e40af"
            icon = "⭐"
        else:
            bg, color = "#f3f4f6", "#6b7280"
            icon = "📊"

        return format_html(
            '<span style="background: {}; color: {}; padding: 6px 12px; '
            'border-radius: 6px; font-weight: 600; font-size: 11px;">{} {} cars</span>',
            bg, color, icon, count
        )

    usage_count.short_description = "Used In"

    def created_display(self, obj):
        return obj.created_at.strftime("%b %d, %Y")

    created_display.short_description = "Created"
    created_display.admin_order_field = "created_at"


# ============================================================================
# CAR ADMIN - THE STAR OF THE SHOW
# ============================================================================

@admin.register(Car)
class CarAdmin(ModelAdmin):
    compressed_fields = True
    warn_unsaved_form = True

    list_display = [
        "car_showcase",
        "price_display",
        "specs_summary",
        "condition_badge",
        "engagement_metrics",
        "seller_info",
        "status_indicators",
    ]

    list_filter = [
        "make",
        "condition",
        "fuel_type",
        "transmission",
        "category",
        "year",
        "is_featured",
        "created_at",
    ]

    list_filter_submit = True
    search_fields = ["make", "model", "description", "vin", "registration_number"]
    readonly_fields = ["views_count", "created_at", "updated_at"]
    inlines = [CarPhotoInline]
    list_per_page = 20

    fieldsets = (
        ("🚗 Vehicle Identity", {
            "fields": ("make", "model", "year", "category", "condition"),
            "description": "Core vehicle information and classification"
        }),
        ("💰 Pricing & Value", {
            "fields": ("price", "currency", "is_featured"),
            "description": "Set pricing and featured status"
        }),
        ("📝 Description & Details", {
            "fields": ("description",),
            "description": "Detailed description for potential buyers"
        }),
        ("⚙️ Technical Specifications", {
            "fields": (
                "mileage",
                "fuel_type",
                "transmission",
                "drive_type",
                "engine_size",
                "horsepower",
                "torque",
                "cylinders",
            ),
            "classes": ["collapse"],
        }),
        ("🎨 Physical Attributes", {
            "fields": ("seats", "doors", "color"),
            "classes": ["collapse"],
        }),
        ("🔑 Legal & Identification", {
            "fields": ("vin", "registration_number"),
            "classes": ["collapse"],
        }),
        ("✨ Features & Amenities", {
            "fields": ("features",),
        }),
        ("👤 Ownership", {
            "fields": ("seller",),
        }),
        ("📊 Analytics & Metadata", {
            "fields": ("views_count", "created_at", "updated_at"),
            "classes": ["collapse"],
        }),
    )

    filter_horizontal = ["features"]

    actions = [
        "mark_as_featured",
        "unmark_as_featured",
        "reset_view_count",
    ]

    ordering = ["-created_at"]

    # ========================================================================
    # CUSTOM DISPLAY METHODS
    # ========================================================================

    def car_showcase(self, obj):
        # Get primary photo
        primary_photo = obj.photos.filter(is_primary=True).first()
        photo_url = primary_photo.photo.url if primary_photo else None

        if photo_url:
            photo_html = format_html(
                '<img src="{}" style="width: 80px; height: 80px; object-fit: cover; '
                'border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />',
                photo_url
            )
        else:
            photo_html = mark_safe(
                '<div style="width: 80px; height: 80px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
                'border-radius: 10px; display: flex; align-items: center; justify-content: center; '
                'color: white; font-size: 32px; box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);">🚗</div>'
            )

        return format_html(
            '<div style="display: flex; align-items: center; gap: 16px;">'
            '{}'
            '<div>'
            '<div style="font-weight: 700; font-size: 15px; color: #111827; margin-bottom: 4px;">{} {}</div>'
            '<div style="color: #6b7280; font-size: 12px;">Year: {} • ID: {}</div>'
            '</div>'
            '</div>',
            photo_html, obj.make, obj.model, obj.year, obj.id
        )

    car_showcase.short_description = "Vehicle"
    car_showcase.admin_order_field = "make"

    def price_display(self, obj):
        price_color = "#059669" if obj.price < 50000 else "#dc2626" if obj.price > 150000 else "#2563eb"
        formatted_price = "${:,.0f}".format(obj.price)
        return format_html(
            '<div style="text-align: left;">'
            '<div style="font-weight: 700; font-size: 16px; color: {};">{}</div>'
            '<div style="color: #9ca3af; font-size: 11px;">{}</div>'
            '</div>',
            price_color, formatted_price, obj.currency
        )

    price_display.short_description = "Price"
    price_display.admin_order_field = "price"

    def specs_summary(self, obj):
        specs = []

        # Fuel type
        fuel_icons = {
            "gasoline": "⛽",
            "diesel": "🛢️",
            "electric": "⚡",
            "hybrid": "🔋",
            "plugin_hybrid": "🔌",
            "cng": "💨",
            "lpg": "🌿",
        }
        fuel_icon = fuel_icons.get(obj.fuel_type, "⛽")

        specs.append(format_html(
            '<span style="background: #f3f4f6; color: #374151; padding: 4px 8px; '
            'border-radius: 6px; font-size: 10px; font-weight: 600;">{} {}</span>',
            fuel_icon, obj.get_fuel_type_display()
        ))

        # Transmission
        trans_icon = "⚙️" if obj.transmission == "manual" else "🔄"
        specs.append(format_html(
            '<span style="background: #f3f4f6; color: #374151; padding: 4px 8px; '
            'border-radius: 6px; font-size: 10px; font-weight: 600;">{} {}</span>',
            trans_icon, obj.get_transmission_display()
        ))

        # Mileage
        mileage_km = obj.mileage
        if mileage_km < 50000:
            mileage_color = "#10b981"
        elif mileage_km < 150000:
            mileage_color = "#f59e0b"
        else:
            mileage_color = "#ef4444"
        formatted_mileage = "{:,}".format(mileage_km)

        specs.append(format_html(
            '<span style="background: {}20; color: {}; padding: 4px 8px; '
            'border-radius: 6px; font-size: 10px; font-weight: 600;">📏 {} km</span>',
            mileage_color, mileage_color, formatted_mileage
        ))

        return mark_safe('<div style="display: flex; flex-direction: column; gap: 4px;">' +
                         ''.join([str(s) for s in specs]) + '</div>')

    specs_summary.short_description = "Specifications"

    def condition_badge(self, obj):
        condition_config = {
            "excellent": {"color": "#059669", "bg": "#d1fae5", "icon": "💎"},
            "very_good": {"color": "#10b981", "bg": "#d1fae5", "icon": "⭐"},
            "good": {"color": "#3b82f6", "bg": "#dbeafe", "icon": "👍"},
            "fair": {"color": "#f59e0b", "bg": "#fef3c7", "icon": "⚠️"},
            "poor": {"color": "#ef4444", "bg": "#fee2e2", "icon": "🔧"},
        }

        config = condition_config.get(obj.condition, condition_config["good"])

        return format_html(
            '<span style="background: {}; color: {}; padding: 8px 14px; '
            'border-radius: 8px; font-weight: 700; font-size: 11px; display: inline-block; '
            'box-shadow: 0 2px 4px rgba(0,0,0,0.1);">{} {}</span>',
            config["bg"], config["color"], config["icon"], obj.get_condition_display().upper()
        )

    condition_badge.short_description = "Condition"
    condition_badge.admin_order_field = "condition"

    def engagement_metrics(self, obj):
        views = obj.views_count
        favorites = obj.favourited_by.count()

        if views > 1000:
            view_color = "#dc2626"
            view_icon = "🔥"
        elif views > 100:
            view_color = "#f59e0b"
            view_icon = "👀"
        else:
            view_color = "#6b7280"
            view_icon = "👁️"

        metrics = [
            format_html(
                '<div style="background: {}20; color: {}; padding: 6px 10px; '
                'border-radius: 6px; font-size: 11px; font-weight: 600;">{} {} views</div>',
                view_color, view_color, view_icon, views
            )
        ]

        if favorites > 0:
            metrics.append(format_html(
                '<div style="background: #fce7f3; color: #be123c; padding: 6px 10px; '
                'border-radius: 6px; font-size: 11px; font-weight: 600;">❤️ {} saved</div>',
                favorites
            ))

        return mark_safe('<div style="display: flex; flex-direction: column; gap: 4px;">' +
                         ''.join([str(m) for m in metrics]) + '</div>')

    engagement_metrics.short_description = "Engagement"

    def seller_info(self, obj):
        seller_name = f"{obj.seller.first_name} {obj.seller.last_name}".strip() or \
                      obj.seller.email.split('@')[0]

        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 32px; height: 32px; border-radius: 50%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; font-size: 12px;">'
            '{}'
            '</div>'
            '<div style="font-size: 12px; font-weight: 600; color: #374151;">{}</div>'
            '</div>',
            seller_name[0].upper(), seller_name
        )

    seller_info.short_description = "Seller"
    seller_info.admin_order_field = "seller"

    def status_indicators(self, obj):
        badges = []

        if obj.is_featured:
            badges.append(
                '<span style="background: linear-gradient(135deg, #f59e0b 0%, #dc2626 100%); '
                'color: white; padding: 6px 10px; border-radius: 6px; font-size: 10px; '
                'font-weight: 700; box-shadow: 0 2px 6px rgba(245, 158, 11, 0.4);">⭐ FEATURED</span>'
            )

        # Check if has listing
        if hasattr(obj, 'listing'):
            status = obj.listing.status
            status_config = {
                "draft": {"bg": "#f3f4f6", "color": "#6b7280", "icon": "📝"},
                "published": {"bg": "#dcfce7", "color": "#15803d", "icon": "✅"},
                "sold": {"bg": "#fee2e2", "color": "#991b1b", "icon": "🏷️"},
                "disabled": {"bg": "#fef3c7", "color": "#92400e", "icon": "⏸️"},
            }
            config = status_config.get(status, status_config["draft"])
            badges.append(format_html(
                '<span style="background: {}; color: {}; padding: 6px 10px; '
                'border-radius: 6px; font-size: 10px; font-weight: 700;">{} {}</span>',
                config["bg"], config["color"], config["icon"], status.upper()
            ))

        # Photo count
        photo_count = obj.photos.count()
        if photo_count > 0:
            badges.append(format_html(
                '<span style="background: #dbeafe; color: #1e40af; padding: 6px 10px; '
                'border-radius: 6px; font-size: 10px; font-weight: 700;">📸 {}</span>',
                photo_count
            ))

        return mark_safe(
            '<div style="display: flex; flex-direction: column; gap: 4px; align-items: flex-start;">' +
            ''.join(badges) + '</div>')

    status_indicators.short_description = "Status"

    # ========================================================================
    # ACTIONS
    # ========================================================================

    @action(description="⭐ Mark as Featured")
    def mark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(
            request,
            f"Successfully marked {updated} car(s) as featured! 🎉",
        )

    @action(description="❌ Remove Featured Status")
    def unmark_as_featured(self, request, queryset):
        updated = queryset.update(is_featured=False)
        self.message_user(
            request,
            f"Removed featured status from {updated} car(s).",
        )

    @action(description="🔄 Reset View Count")
    def reset_view_count(self, request, queryset):
        updated = queryset.update(views_count=0)
        self.message_user(
            request,
            f"Reset view count for {updated} car(s).",
        )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("seller", "category", "listing").prefetch_related("photos", "features", "favourited_by")


# ============================================================================
# LISTING ADMIN - COMPLETELY SEPARATE
# ============================================================================

@admin.register(Listing)
class ListingAdmin(ModelAdmin):
    list_display = [
        "listing_showcase",
        "status_badge",
        "seller_card",
        "dates_timeline",
        "contact_info",
    ]

    list_filter = ["status", "published_at", "created_at"]
    list_filter_submit = True
    search_fields = ["car__make", "car__model", "seller__email", "contact_phone", "contact_email"]
    readonly_fields = ["published_at", "sold_at", "created_at", "updated_at"]
    list_per_page = 25

    fieldsets = (
        ("🚗 Vehicle", {
            "fields": ("car",),
        }),
        ("📊 Listing Status", {
            "fields": ("status",),
        }),
        ("📞 Contact Information", {
            "fields": ("contact_phone", "contact_email"),
            "description": "Override seller's default contact information"
        }),
        ("👤 Seller", {
            "fields": ("seller",),
        }),
        ("📅 Timeline", {
            "fields": ("published_at", "sold_at", "created_at", "updated_at"),
            "classes": ["collapse"],
        }),
    )

    actions = [
        "publish_listings",
        "mark_as_sold",
        "disable_listings",
        "revert_to_draft",
    ]

    ordering = ["-created_at"]

    def listing_showcase(self, obj):
        car = obj.car
        primary_photo = car.photos.filter(is_primary=True).first()
        photo_url = primary_photo.photo.url if primary_photo else None

        if photo_url:
            photo_html = format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; '
                'border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);" />',
                photo_url
            )
        else:
            photo_html = mark_safe(
                '<div style="width: 60px; height: 60px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
                'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
                'color: white; font-size: 24px;">🚗</div>'
            )
        formatted_price = "${:,.0f}".format(car.price)

        return format_html(
            '<div style="display: flex; align-items: center; gap: 12px;">'
            '{}'
            '<div>'
            '<div style="font-weight: 600; font-size: 13px; color: #111827;">{} {}</div>'
            '<div style="color: #6b7280; font-size: 11px;">{} • {}</div>'
            '</div>'
            '</div>',
            photo_html, car.make, car.model, car.year, formatted_price
        )

    listing_showcase.short_description = "Listing"

    def status_badge(self, obj):
        status_config = {
            "draft": {
                "bg": "linear-gradient(135deg, #9ca3af 0%, #6b7280 100%)",
                "icon": "📝",
                "text": "DRAFT"
            },
            "published": {
                "bg": "linear-gradient(135deg, #10b981 0%, #059669 100%)",
                "icon": "🌐",
                "text": "LIVE"
            },
            "sold": {
                "bg": "linear-gradient(135deg, #dc2626 0%, #991b1b 100%)",
                "icon": "✅",
                "text": "SOLD"
            },
            "disabled": {
                "bg": "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)",
                "icon": "⏸️",
                "text": "PAUSED"
            },
        }

        config = status_config.get(obj.status, status_config["draft"])

        return format_html(
            '<div style="background: {}; color: white; padding: 10px 16px; '
            'border-radius: 8px; font-weight: 700; font-size: 12px; display: inline-block; '
            'box-shadow: 0 4px 8px rgba(0,0,0,0.2); text-align: center;">'
            '<div>{}</div>'
            '<div style="font-size: 10px; margin-top: 2px;">{}</div>'
            '</div>',
            config["bg"], config["icon"], config["text"]
        )

    status_badge.short_description = "Status"
    status_badge.admin_order_field = "status"

    def seller_card(self, obj):
        seller_name = f"{obj.seller.first_name} {obj.seller.last_name}".strip() or \
                      obj.seller.email.split('@')[0]

        return format_html(
            '<div style="display: flex; align-items: center; gap: 10px;">'
            '<div style="width: 36px; height: 36px; border-radius: 50%; '
            'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); '
            'display: flex; align-items: center; justify-content: center; '
            'color: white; font-weight: 700; font-size: 14px; box-shadow: 0 2px 6px rgba(102, 126, 234, 0.4);">'
            '{}'
            '</div>'
            '<div>'
            '<div style="font-weight: 600; font-size: 12px; color: #111827;">{}</div>'
            '<div style="color: #9ca3af; font-size: 10px;">{}</div>'
            '</div>'
            '</div>',
            seller_name[0].upper(), seller_name, obj.seller.email
        )

    seller_card.short_description = "Seller"
    seller_card.admin_order_field = "seller"

    def dates_timeline(self, obj):
        timeline = []

        # Created
        timeline.append(format_html(
            '<div style="font-size: 11px; color: #6b7280;">'
            '📅 Created: <strong>{}</strong>'
            '</div>',
            obj.created_at.strftime("%b %d, %Y")
        ))

        # Published
        if obj.published_at:
            timeline.append(format_html(
                '<div style="font-size: 11px; color: #10b981;">'
                '🌐 Published: <strong>{}</strong>'
                '</div>',
                obj.published_at.strftime("%b %d, %Y")
            ))

        # Sold
        if obj.sold_at:
            timeline.append(format_html(
                '<div style="font-size: 11px; color: #dc2626;">'
                '✅ Sold: <strong>{}</strong>'
                '</div>',
                obj.sold_at.strftime("%b %d, %Y")
            ))

        return mark_safe('<div style="display: flex; flex-direction: column; gap: 4px;">' +
                         ''.join([str(t) for t in timeline]) + '</div>')

    dates_timeline.short_description = "Timeline"

    def contact_info(self, obj):
        info = []

        if obj.contact_phone:
            info.append(format_html(
                '<div style="background: #dbeafe; color: #1e40af; padding: 4px 8px; '
                'border-radius: 6px; font-size: 10px; font-weight: 600;">📱 {}</div>',
                obj.contact_phone
            ))

        if obj.contact_email:
            info.append(format_html(
                '<div style="background: #fef3c7; color: #92400e; padding: 4px 8px; '
                'border-radius: 6px; font-size: 10px; font-weight: 600;">📧 {}</div>',
                obj.contact_email
            ))

        if not info:
            return mark_safe(
                '<span style="color: #9ca3af; font-size: 11px;">Using seller defaults</span>')

        return mark_safe('<div style="display: flex; flex-direction: column; gap: 4px;">' +
                         ''.join([str(i) for i in info]) + '</div>')

    contact_info.short_description = "Contact"

    # ========================================================================
    # ACTIONS
    # ========================================================================

    @action(description="🌐 Publish Listings")
    def publish_listings(self, request, queryset):
        from django.utils import timezone
        count = 0
        for listing in queryset:
            if listing.status != "published":
                listing.status = "published"
                if not listing.published_at:
                    listing.published_at = timezone.now()
                listing.save()
                count += 1

        self.message_user(
            request,
            f"Successfully published {count} listing(s)! 🎉",
        )

    @action(description="✅ Mark as Sold")
    def mark_as_sold(self, request, queryset):
        from django.utils import timezone
        count = 0
        for listing in queryset:
            if listing.status != "sold":
                listing.status = "sold"
                if not listing.sold_at:
                    listing.sold_at = timezone.now()
                listing.save()
                count += 1

        self.message_user(
            request,
            f"Marked {count} listing(s) as sold! 💰",
        )

    @action(description="⏸️ Disable Listings")
    def disable_listings(self, request, queryset):
        updated = queryset.update(status="disabled")
        self.message_user(
            request,
            f"Disabled {updated} listing(s).",
        )

    @action(description="📝 Revert to Draft")
    def revert_to_draft(self, request, queryset):
        updated = queryset.update(status="draft")
        self.message_user(
            request,
            f"Reverted {updated} listing(s) to draft status.",
        )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("car", "seller").prefetch_related("car__photos")


# ============================================================================
# FAVOURITE ADMIN
# ============================================================================

@admin.register(Favourite)
class FavouriteAdmin(ModelAdmin):
    list_display = ["favourite_card", "user_info", "created_display"]
    list_filter = ["created_at"]
    search_fields = ["user__email", "car__make", "car__model"]
    readonly_fields = ["created_at"]
    list_per_page = 30

    def favourite_card(self, obj):
        car = obj.car
        primary_photo = car.photos.filter(is_primary=True).first()
        photo_url = primary_photo.photo.url if primary_photo else None

        if photo_url:
            photo_html = format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; '
                'border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.1);" />',
                photo_url
            )
        else:
            photo_html = mark_safe(
                '<div style="width: 50px; height: 50px; background: linear-gradient(135deg, #ec4899 0%, #be123c 100%); '
                'border-radius: 8px; display: flex; align-items: center; justify-content: center; '
                'color: white; font-size: 20px;">🚗</div>'
            )
        formatted_price = "${:,.0f}".format(car.price)

        return format_html(
            '<div style="display: flex; align-items: center; gap: 12px;">'
            '<div style="position: relative;">'
            '{}'
            '<div style="position: absolute; top: -5px; right: -5px; background: #fce7f3; '
            'border-radius: 50%; width: 24px; height: 24px; display: flex; '
            'align-items: center; justify-content: center; font-size: 14px;">❤️</div>'
            '</div>'
            '<div>'
            '<div style="font-weight: 600; font-size: 13px; color: #111827;">{} {}</div>'
            '<div style="color: #6b7280; font-size: 11px;">{} • {}</div>'
            '</div>'
            '</div>',
            photo_html, car.make, car.model, car.year, formatted_price
        )

    favourite_card.short_description = "Favourite Car"

    def user_info(self, obj):
        user_name = f"{obj.user.first_name} {obj.user.last_name}".strip() or \
                    obj.user.email.split('@')[0]

        return format_html(
            '<div style="display: flex; align-items: center; gap: 8px;">'
            '<div style="width: 32px; height: 32px; border-radius: 50%; '
            'background: linear-gradient(135deg, #ec4899 0%, #be123c 100%); '
            'display: flex; align-items: center; justify-content: center; '
            'color: white; font-weight: 600; font-size: 12px;">'
            '{}'
            '</div>'
            '<div style="font-size: 12px; font-weight: 600; color: #374151;">{}</div>'
            '</div>',
            user_name[0].upper(), user_name
        )

    user_info.short_description = "User"
    user_info.admin_order_field = "user"

    def created_display(self, obj):
        delta = now() - obj.created_at
        if delta.days == 0:
            return mark_safe('<span style="color: #10b981; font-weight: 600;">Today</span>')
        elif delta.days == 1:
            return "Yesterday"
        elif delta.days < 7:
            return f"{delta.days}d ago"
        else:
            return obj.created_at.strftime("%b %d, %Y")

    created_display.short_description = "Saved On"
    created_display.admin_order_field = "created_at"

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related("car", "user").prefetch_related("car__photos")



def get_car_count(request):
    """Dynamic car count badge"""
    from apps.cars.models import Car
    count = Car.objects.count()
    return f"{count}"


def get_active_listings_count(request):
    """Dynamic active listings count"""
    from apps.cars.models import Listing
    count = Listing.objects.filter(status='published').count()
    if count > 0:
        return f"{count}"
    return None  # Don't show badge if 0