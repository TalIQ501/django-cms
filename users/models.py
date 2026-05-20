from django.contrib.auth.models import AbstractUser
from django.db import models

class Department(models.Model):
    id = models.AutoField(
        primary_key=True
    )
    name = models.CharField()
    status = models.CharField()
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