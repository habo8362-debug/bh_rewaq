from django.contrib import admin
from .models import StudentRecord


@admin.register(StudentRecord)
class StudentRecordAdmin(admin.ModelAdmin):
    list_display = ("full_name", "national_id", "seat_no", "sect")
    search_fields = ("full_name", "national_id")

# Register your models here.
