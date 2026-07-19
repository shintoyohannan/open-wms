"""Admin registrations for inventory models, enabling quick CRUD for testing."""

from django.contrib import admin

from .models import Item, Location, Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "timezone", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_active",)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        "bin_code",
        "warehouse",
        "zone",
        "location_type",
        "capacity",
        "is_active",
    )
    list_filter = ("warehouse", "location_type", "is_active")
    search_fields = ("bin_code", "zone", "aisle")


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = (
        "sku_code",
        "name",
        "uom",
        "lot_tracked",
        "serial_tracked",
        "is_active",
    )
    search_fields = ("sku_code", "name")
    list_filter = ("lot_tracked", "serial_tracked", "is_active")
