from django.db import models
from django.conf import settings

import uuid

class ComplaintCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField()
    active_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='complaint_category_active_user'
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='complaint_category_added_by'
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

# Create your models here.
class ComplaintSubCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField()
    complaint_category = models.ForeignKey(
        ComplaintCategory,
        on_delete=models.CASCADE
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class ComplaintType(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.TextField()
    complaint_subcategory = models.ForeignKey(
        ComplaintSubCategory,
        on_delete=models.CASCADE
    )
    time_to_complete = models.IntegerField()
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name
    

class Complaint(models.Model):
    PRIORITY_CHOICES = [
        (1, 'NORMAL'),
        (2, 'HIGH'),
        (3, 'MOST IMMEDIATE')
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    date_registered = models.DateTimeField(auto_now_add=True)
    description = models.CharField()
    status = models.CharField()
    priority = models.PositiveSmallIntegerField(
        default=1,
        choices=PRIORITY_CHOICES
    )
    ext_no = models.IntegerField()
    resolution_hours = models.PositiveSmallIntegerField(
        default=1
    )
    complaint_type = models.ForeignKey(
        ComplaintType,
        on_delete=models.SET_NULL,
        null=True
    )
    trs_time = models.DateTimeField(auto_now_add=True)
    
class ComplaintActionLog(models.Model):
    ACTION_CHOICES = [
        ('initiated', 'INITIATED'),
        ('resolved', 'RESOLVED'),
        ('in_progress', 'IN-PROGRESS'),
        ('on_hold', 'ON-HOLD'),
        ('satisfactory', 'CLOSED/SATISFACTORY')
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='log_marked_by',
        editable=False
    )
    marked_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='log_marked_to',
        editable=False
    )
    mark_level = models.IntegerField(editable=False)
    remarks = models.CharField(editable=False)
    order_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='log_order_by'
    )
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.PROTECT,
        editable=False
    )
    action = models.CharField(choices=ACTION_CHOICES)
    trs_time = models.DateTimeField(auto_now_add=True)
