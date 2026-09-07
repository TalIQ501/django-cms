from django.db import models
from django.conf import settings

# Create your models here.
class Company(models.Model):
    name = models.CharField(max_length=50)

    STATUS_CHOICES = [
        ('active', 'ACTIVE'),
        ('inactive', 'IN-ACTIVE')
    ]

    status = models.CharField(
        choices=STATUS_CHOICES,
        default='active'
    )
    abbr = models.CharField(
        max_length=5
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    image = models.CharField(
        max_length=500,
        null=True,
        blank=True
    )
    trs_time = models.DateTimeField(auto_now_add=True)


    def __str__(self) -> str:
        return self.name