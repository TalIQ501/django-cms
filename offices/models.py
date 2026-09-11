from django.db import models
from django.conf import settings

from companies.models import Company

from datetime import date

# Create your models here.
class Office(models.Model):
    FLOOR_CHOICES = [
        ('ground', 'Ground Floor'),
        ('first', 'First Floor'),
        ('second', 'Second Floor'),
        ('third', 'Third Floor'),
        ('fourth', 'Fourth Floor'),
        ('fifth', 'Fifth Floor'),
        ('sixth', 'Sixth Floor'),
        ('seventh', 'Seventh Floor'),
        ('mezzanine', 'Mezzanine Floor'),
    ]

    STATUS_CHOICES = [
        ('active', 'ACTIVE'),
        ('inactive', 'INACTIVE')
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT
    )
    office_no = models.TextField(max_length=20)
    floor_no = models.TextField(choices=FLOOR_CHOICES)
    office_status = models.TextField(choices=STATUS_CHOICES)
    office_name = models.TextField(null=True, blank=True, max_length=20)
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.office_name or ''


class OfficeAllocation(models.Model):
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        null=True   
    )
    office = models.ForeignKey(
        Office,
        on_delete=models.PROTECT
    )
    start_date = models.DateField(
        default=date.today,
        null=False
    )
    end_date = models.DateField(
        null=True,
        blank=True,
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['office'],
                condition=models.Q(end_date__isnull=True),
                name='unique_active_allocation_per_office',
            )
        ]

        indexes = [
            models.Index(fields=['office', 'end_date']),
        ]

    def __str__(self):
        return f'{self.office} - {self.company}'