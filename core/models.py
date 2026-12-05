from uuid import uuid4

from django.db import models


class DemoBudget(models.Model):
    """Shared fixed-window quota for the public crypto demos."""

    window = models.BigIntegerField(default=0)
    used = models.PositiveIntegerField(default=0)


class LabCompletion(models.Model):
    """A recorded pass for a version of one lab's completion checks."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    learner = models.UUIDField()
    lab_slug = models.SlugField()
    lab_title = models.CharField(max_length=160)
    lab_revision = models.PositiveIntegerField(default=1)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("learner", "lab_slug", "lab_revision"), name="unique_lab_pass"),
        ]
