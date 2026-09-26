from django.db import models
from django.conf import settings

from config.validators import numeric_validator
from offices.models import OfficeAllocation
from django.core.validators import MinValueValidator

# Create your models here.
class ComplaintCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    active_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='complaint_category_active_user',
        null=True,
        blank=True
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='complaint_category_added_by'
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class ComplaintSubCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    complaint_category = models.ForeignKey(
        ComplaintCategory,
        on_delete=models.PROTECT
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class ComplaintType(models.Model):
    TIME_TYPES = [
        ('hours', 'HOURS'),
        ('days', 'DAYS'),
        ('weeks', 'WEEKS')
    ]

    name = models.TextField(max_length=50, unique=True)
    complaint_subcategory = models.ForeignKey(
        ComplaintSubCategory,
        on_delete=models.PROTECT
    )
    time_to_complete = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    time_type = models.CharField(choices=TIME_TYPES)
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

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    date_registered = models.DateTimeField(auto_now_add=True)
    description = models.CharField(max_length=300)
    priority = models.PositiveSmallIntegerField(
        default=1,
        choices=PRIORITY_CHOICES
    )
    ext_no = models.IntegerField()
    contact_no = models.CharField(
        max_length=20,
        validators=[numeric_validator]
    )
    resolution_hours = models.PositiveSmallIntegerField(
        default=1
    )
    resolution_time = models.DateTimeField(null=True, blank=True)
    complaint_type = models.ForeignKey(
        ComplaintType,
        on_delete=models.PROTECT,
        null=True
    )
    office_allocation = models.ForeignKey(
        OfficeAllocation,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True, db_index=True)


class ComplaintActionLog(models.Model):
    ACTION_CHOICES = [
        ('initiated', 'INITIATED'),
        ('resolved', 'RESOLVED'),
        ('in_progress', 'IN-PROGRESS'),
        ('on_hold', 'ON-HOLD'),
        ('satisfactory', 'CLOSED/SATISFACTORY'),
        ('overdue', 'OVERDUE'),
        ('forward', 'MARK FORWARD'),
        ('backward', 'MARK BACKWARD'),
        ('unsatisfactory', 'UNSATISFACTORY'),
        ('reassign', 'REASSIGNED')
    ]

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
    remarks = models.CharField(max_length=50)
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
    action = models.CharField(choices=ACTION_CHOICES, max_length=50)
    trs_time = models.DateTimeField(auto_now_add=True, db_index=True)


class Comment(models.Model):
    comment = models.CharField(max_length=50)
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.PROTECT
    )
    made_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )
    trs_time = models.DateTimeField(auto_now_add=True)