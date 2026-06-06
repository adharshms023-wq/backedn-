from django.urls import path
from .views import (
    dashboard,
    employees,
    dashboard_api,
    employees_api,
    mark_attendance,
    export_report,
)

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("employees/", employees, name="employees"),

    # React APIs
    path("api/dashboard/", dashboard_api),
    path("api/employees/", employees_api),
    path("api/mark_attendance/", mark_attendance),
    path("api/export_report/", export_report),
]