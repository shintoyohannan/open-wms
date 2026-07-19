"""Admin registrations for inventory models, enabling quick CRUD for testing."""

from django.contrib import admin

from .models import InventoryRecord, Item, Location, StockMovement, Warehouse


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


@admin.register(InventoryRecord)
class InventoryRecordAdmin(admin.ModelAdmin):
    list_display = (
        "item",
        "location",
        "quantity_on_hand",
        "quantity_reserved",
        "quantity_available",
        "status",
    )
    list_filter = ("warehouse", "status")
    search_fields = (
        "item__sku_code",
        "location__bin_code",
        "lot_number",
        "serial_number",
    )


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "movement_type",
        "item",
        "from_location",
        "to_location",
        "quantity",
        "performed_by",
        "created_at",
    )
    list_filter = ("movement_type", "created_at")
    search_fields = ("item__sku_code", "reference_id")
    readonly_fields = [f.name for f in StockMovement._meta.fields]

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion from admin — this is an append-only audit ledger."""
        return False
