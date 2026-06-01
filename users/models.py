from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class Department(models.Model):
    id = models.AutoField(
        primary_key=True
    )
    name = models.CharField()
    status = models.CharField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='dept_added_by'
    )
    trs_time = models.DateTimeField(auto_now_add=True)

class User(AbstractUser):
    status = models.CharField(
        default='active'
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True
    ),
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True
    )