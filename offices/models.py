from django.db import models
from django.conf import settings

from companies.models import Company

from datetime import date

# Create your models here.
class OfficeType(models.Model):
    name = models.CharField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class Building(models.Model):
    name = models.TextField()
    address = models.TextField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class Office(models.Model):
    office_no = models.TextField()
    floor_no = models.TextField()
    office_status = models.TextField()
    office_type = models.ForeignKey(
        OfficeType,
        on_delete=models.SET_NULL,
        null=True
    )
    office_name = models.TextField(null=True, blank=True)
    building = models.ForeignKey(
        Building,
        on_delete=models.CASCADE
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.office_name or self.office_no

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
        blank=True
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.office} - {self.company}'