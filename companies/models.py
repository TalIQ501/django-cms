from django.db import models
import uuid

# Create your models here.
class Companies(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )
    name = models.CharField()
    status = models.CharField()
    company_abbr = models.CharField(
        max_length=5
    )
    trs_time = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name