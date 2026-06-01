from django.db import models
from django.conf import settings
import uuid

# Create your models here.
class Company(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField()

    STATUS_CHOICES = [
        ('active', 'ACTIVE'),
        ('inactive', 'IN-ACTIVE')
    ]

    status = models.CharField(
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )
    abbr = models.CharField(
        max_length=5
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name