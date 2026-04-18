from django.db import models


class TimeStampedModel(models.Model):
    """Abstract base with created/updated audit columns."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
