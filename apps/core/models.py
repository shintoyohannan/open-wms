"""Shared abstract base models used across all WMS apps."""

import uuid

from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base model that tracks creation and update timestamps.

    All domain models in this project should inherit from this to ensure
    consistent audit metadata (created_at, updated_at) without repeating
    the fields in every model.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
