"""Core inventory models: Warehouse, Location (bin), and Item (SKU).

These form the foundation of the WMS data model. Every other module
(receiving, picking, shipping) will reference these entities.
"""

from django.db import models

from apps.core.models import TimeStampedModel


class Warehouse(TimeStampedModel):
    """A physical warehouse facility.

    Multiple warehouses support the multi-site operation model used by
    enterprise WMS platforms (e.g., a retailer with several DCs).
    """

    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True)
    address = models.TextField(blank=True)
    timezone = models.CharField(max_length=50, default="UTC")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Location(TimeStampedModel):
    """A storage or operational location (bin) within a warehouse.

    Locations are typed (receiving, storage, pick face, staging, shipping)
    to support directed putaway and picking logic in later phases.
    """

    class LocationType(models.TextChoices):
        RECEIVING = "RECEIVING", "Receiving"
        STORAGE = "STORAGE", "Storage"
        PICK = "PICK", "Pick Face"
        STAGING = "STAGING", "Staging"
        SHIPPING = "SHIPPING", "Shipping"

    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.CASCADE, related_name="locations"
    )
    zone = models.CharField(max_length=50)
    aisle = models.CharField(max_length=20, blank=True)
    rack = models.CharField(max_length=20, blank=True)
    level = models.CharField(max_length=20, blank=True)
    bin_code = models.CharField(max_length=50)
    location_type = models.CharField(
        max_length=20, choices=LocationType.choices, default=LocationType.STORAGE
    )
    capacity = models.PositiveIntegerField(
        default=0, help_text="Max units this location can hold. 0 = unlimited."
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["warehouse", "zone", "aisle", "rack", "level"]
        unique_together = ("warehouse", "bin_code")

    def __str__(self) -> str:
        return f"{self.warehouse.code}/{self.bin_code}"


class Item(TimeStampedModel):
    """A stock-keeping unit (SKU) that can be stored and moved in the warehouse."""

    sku_code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    uom = models.CharField(
        max_length=20, default="EA", help_text="Unit of measure, e.g. EA, CASE, PALLET"
    )
    weight_kg = models.DecimalField(
        max_digits=10, decimal_places=3, null=True, blank=True
    )
    length_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    width_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    height_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    lot_tracked = models.BooleanField(default=False)
    serial_tracked = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sku_code"]

    def __str__(self) -> str:
        return f"{self.sku_code} - {self.name}"
