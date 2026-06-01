from django.db import models
from django.conf import settings
import uuid

from companies.models import Company

# Create your models here.
class OfficeType(models.Model):
    id = models.AutoField(
        primary_key=True,
        editable=False
    )
    name = models.CharField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class Building(models.Model):
    id = models.AutoField(
        primary_key=True,
        editable=False
    )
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
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    office_no = models.TextField()
    floor_no = models.TextField()
    office_status = models.TextField()
    office_type = models.ForeignKey(
        OfficeType,
        on_delete=models.SET_NULL,
        null=True
    )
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
        return self.office_no

class OfficeAllocation(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        null=True
    )
    office = models.ForeignKey(
        Office,
        on_delete=models.PROTECT
    )
    start_date = models.DateField(null=False)
    end_date = models.DateField(null=True)
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.office