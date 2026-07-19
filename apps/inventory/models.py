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


class InventoryRecord(TimeStampedModel):
    """Tracks the quantity of a specific item at a specific location.

    This is the current-state snapshot of inventory. It should always be
    derivable from summing StockMovement rows for the same item/location,
    but is kept as a materialized record for fast lookups (avoiding an
    expensive aggregation query on every read).
    """

    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        ON_HOLD = "ON_HOLD", "On Hold"
        DAMAGED = "DAMAGED", "Damaged"
        QUARANTINE = "QUARANTINE", "Quarantine"

    item = models.ForeignKey(
        Item, on_delete=models.CASCADE, related_name="inventory_records"
    )
    location = models.ForeignKey(
        Location, on_delete=models.CASCADE, related_name="inventory_records"
    )
    warehouse = models.ForeignKey(
        Warehouse, on_delete=models.CASCADE, related_name="inventory_records"
    )
    quantity_on_hand = models.PositiveIntegerField(default=0)
    quantity_reserved = models.PositiveIntegerField(default=0)
    lot_number = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.AVAILABLE
    )

    class Meta:
        ordering = ["item", "location"]
        constraints = [
            models.UniqueConstraint(
                fields=["item", "location", "lot_number", "serial_number", "status"],
                name="unique_inventory_slot",
            )
        ]

    @property
    def quantity_available(self) -> int:
        """Quantity free to allocate: on-hand minus what's already reserved."""
        return self.quantity_on_hand - self.quantity_reserved

    def __str__(self) -> str:
        return (
            f"{self.item.sku_code} @ {self.location.bin_code} ({self.quantity_on_hand})"
        )


class StockMovement(TimeStampedModel):
    """Immutable audit record of every inventory movement.

    This is the append-only ledger every enterprise WMS relies on for
    traceability and compliance. Never update or delete rows here — always
    insert a new movement, even for corrections (insert a reversing entry).
    """

    class MovementType(models.TextChoices):
        RECEIPT = "RECEIPT", "Receipt"
        PUTAWAY = "PUTAWAY", "Putaway"
        PICK = "PICK", "Pick"
        ADJUSTMENT = "ADJUSTMENT", "Adjustment"
        TRANSFER = "TRANSFER", "Transfer"
        SHIPMENT = "SHIPMENT", "Shipment"
        RETURN = "RETURN", "Return"

    item = models.ForeignKey(
        Item, on_delete=models.PROTECT, related_name="stock_movements"
    )
    from_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="movements_from",
        null=True,
        blank=True,
        help_text="Null for inbound movements with no prior location (e.g. receipt).",
    )
    to_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="movements_to",
        null=True,
        blank=True,
        help_text="Null for outbound movements with no destination (e.g. shipment).",
    )
    quantity = models.PositiveIntegerField()
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    performed_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, related_name="stock_movements"
    )
    reference_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="Related order/shipment/ASN ID, if applicable.",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.movement_type} - {self.item.sku_code} x{self.quantity}"
