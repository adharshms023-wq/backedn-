from django.contrib import admin
from .models import Employee, Attendance, LeaveBalance


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("name", "telegram_id")
    search_fields = ("name", "telegram_id")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("employee", "status", "date")
    list_filter = ("status", "date")
    search_fields = ("employee__name", "employee__telegram_id")
    ordering = ("-date",)


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "month",
        "year",
        "total_leaves",
        "used_leaves",
        "remaining_leaves",
    )

    list_filter = ("month", "year")
    search_fields = ("employee__name",)

    def remaining_leaves(self, obj):
        return obj.total_leaves - obj.used_leaves

    remaining_leaves.short_description = "Remaining"