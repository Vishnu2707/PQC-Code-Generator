from django.db import models


class DemoBudget(models.Model):
    """Shared fixed-window quota for the public crypto demos."""

    window = models.BigIntegerField(default=0)
    used = models.PositiveIntegerField(default=0)
