"""Unit tests for core inventory models: Warehouse, Location, Item."""

import pytest
from django.contrib.auth.models import User
from django.db.utils import IntegrityError

from apps.inventory.models import (
    InventoryRecord,
    Item,
    Location,
    StockMovement,
    Warehouse,
)


@pytest.mark.django_db
class TestWarehouse:
    def test_create_warehouse(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        assert wh.code == "DC1"
        assert wh.is_active is True

    def test_code_must_be_unique(self):
        Warehouse.objects.create(name="Main DC", code="DC1")
        with pytest.raises(IntegrityError):
            Warehouse.objects.create(name="Duplicate DC", code="DC1")


@pytest.mark.django_db
class TestLocation:
    def test_create_location(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        loc = Location.objects.create(
            warehouse=wh,
            zone="A",
            bin_code="A-01-01",
            location_type=Location.LocationType.STORAGE,
        )
        assert str(loc) == "DC1/A-01-01"

    def test_bin_code_unique_per_warehouse(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        Location.objects.create(warehouse=wh, zone="A", bin_code="A-01-01")
        with pytest.raises(IntegrityError):
            Location.objects.create(warehouse=wh, zone="A", bin_code="A-01-01")


@pytest.mark.django_db
class TestItem:
    def test_create_item(self):
        item = Item.objects.create(sku_code="SKU-001", name="Widget")
        assert item.uom == "EA"
        assert item.lot_tracked is False

    def test_sku_code_must_be_unique(self):
        Item.objects.create(sku_code="SKU-001", name="Widget")
        with pytest.raises(IntegrityError):
            Item.objects.create(sku_code="SKU-001", name="Duplicate Widget")


@pytest.mark.django_db
class TestInventoryRecord:
    def test_quantity_available_computed_correctly(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        loc = Location.objects.create(warehouse=wh, zone="A", bin_code="A-01-01")
        item = Item.objects.create(sku_code="SKU-001", name="Widget")
        record = InventoryRecord.objects.create(
            item=item,
            location=loc,
            warehouse=wh,
            quantity_on_hand=100,
            quantity_reserved=30,
        )
        assert record.quantity_available == 70

    def test_duplicate_slot_raises_integrity_error(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        loc = Location.objects.create(warehouse=wh, zone="A", bin_code="A-01-01")
        item = Item.objects.create(sku_code="SKU-001", name="Widget")
        InventoryRecord.objects.create(item=item, location=loc, warehouse=wh)
        with pytest.raises(IntegrityError):
            InventoryRecord.objects.create(item=item, location=loc, warehouse=wh)


@pytest.mark.django_db
class TestStockMovement:
    def test_create_receipt_movement(self):
        wh = Warehouse.objects.create(name="Main DC", code="DC1")
        loc = Location.objects.create(warehouse=wh, zone="A", bin_code="A-01-01")
        item = Item.objects.create(sku_code="SKU-001", name="Widget")
        user = User.objects.create_user(username="picker1", password="test")

        movement = StockMovement.objects.create(
            item=item,
            to_location=loc,
            quantity=50,
            movement_type=StockMovement.MovementType.RECEIPT,
            performed_by=user,
        )
        assert movement.from_location is None
        assert str(movement) == "RECEIPT - SKU-001 x50"
