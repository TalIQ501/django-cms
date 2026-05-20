from django.db import models

import uuid

from users.models import User

# Create your models here.
class ComplaintType(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.TextField()
    trs_time = models.DateTimeField(auto_now_add=True)
    time_to_complete = models.IntegerField()
    created = models.DateTimeField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

class ComplaintSubCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField()
    trs_time = models.DateTimeField(auto_now_add=True)
    created = models.DateTimeField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

class ComplaintCategory(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField()
    trs_time = models.DateTimeField(auto_now_add=True)
    activeUserId = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

class Complaint(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    date_registered = models.DateTimeField()
    description = models.CharField()
    status = models.CharField()
    trs_time = models.DateTimeField(auto_now_add=True)
    ext_no = models.IntegerField()
    complaint_type = models.ForeignKey(
        ComplaintType,
        on_delete=models.SET_NULL,
        null=True
    )
    
class ComplaintLog(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    marked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='log_marked_by'
    )
    marked_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='log_marked_to'
    )
    mark_level = models.IntegerField()
    order_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='log_order_by'
    )
    trs_time = models.DateTimeField(auto_now_add=True)

class ActionLog(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    action_date = models.DateTimeField()
    remarks = models.CharField()
    complaint_id = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    
