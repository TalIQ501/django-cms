from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

from config.validators import numeric_validator
from companies.models import Company
from offices.models import OfficeAllocation


class Department(models.Model):
    name = models.CharField(max_length=50)
    status = models.CharField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='dept_added_by'
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    STATUS_CHOICES = [
        ('active', 'ACTIVE'),
        ('inactive', 'INACTIVE')
    ]

    status = models.CharField(
        default='active',
        choices=STATUS_CHOICES
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        validators=[numeric_validator],
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True
    )
    initiator_company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    office_allocation = models.ForeignKey(
        OfficeAllocation,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )
    ext_no = models.CharField(
        max_length=5,
        blank=True,
        validators=[numeric_validator],
    )