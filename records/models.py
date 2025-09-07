from django.db import models


class StudentRecord(models.Model):
    serial_no = models.CharField(max_length=50, blank=True)
    national_id = models.CharField(max_length=20, db_index=True)
    seat_no = models.CharField(max_length=50, blank=True)
    sect = models.CharField(max_length=50, blank=True)
    full_name = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "Record"
        verbose_name_plural = "Records"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.national_id})"

# Create your models here.
