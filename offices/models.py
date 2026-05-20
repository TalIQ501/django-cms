from django.db import models
import uuid

# Create your models here.
class OfficeType(models.Model):
    id = models.AutoField(
        primary_key=True,
        editable=False
    )
    name = models.CharField()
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
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class OfficeAllocation(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    trs_time = models.DateTimeField(auto_now_add=True)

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
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.office_no