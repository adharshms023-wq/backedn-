from django.shortcuts import render
from datetime import date
from .models import Employee, Attendance


def dashboard(request):
    today = date.today()

    total_employees = Employee.objects.count()

    present_today = Attendance.objects.filter(
        date=today,
        status="PRESENT"
    ).count()

    leave_today = Attendance.objects.filter(
        date=today,
        status="LEAVE"
    ).count()

    attendance_rate = 0

    if total_employees > 0:
        attendance_rate = round(
            (present_today / total_employees) * 100,
            2
        )

    recent_attendance = Attendance.objects.select_related(
        "employee"
    ).order_by("-date")[:20]

    return render(
        request,
        "dashboard.html",
        {
            "total_employees": total_employees,
            "present_today": present_today,
            "leave_today": leave_today,
            "attendance_rate": attendance_rate,
            "recent_attendance": recent_attendance,
        },
    )

def employees(request):
    employees = Employee.objects.all()

    return render(
        request,
        "employees.html",
        {
            "employees": employees
        }
    )

from django.http import JsonResponse, HttpResponse


def dashboard_api(request):
    today = date.today()

    total_employees = Employee.objects.count()

    present_today = Attendance.objects.filter(
        date=today,
        status="PRESENT"
    ).count()

    leave_today = Attendance.objects.filter(
        date=today,
        status="LEAVE"
    ).count()

    attendance_rate = 0

    if total_employees > 0:
        attendance_rate = round(
            (present_today / total_employees) * 100,
            2
        )

    return JsonResponse({
        "total_employees": total_employees,
        "present_today": present_today,
        "leave_today": leave_today,
        "attendance_rate": attendance_rate
    })


from django.http import JsonResponse
from .models import Employee

def employees_api(request):
    employees = list(
        Employee.objects.values(
            "id",
            "name",
            "telegram_id",
            "joined_at"
        )
    )

    return JsonResponse(employees, safe=False)

# New endpoint to mark attendance (placeholder implementation)
from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def mark_attendance(request):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)
    try:
        data = json.loads(request.body)
        employee_id = data.get("employee_id")
        status = data.get("status", "PRESENT")
        # Simple creation; in real app, validate employee exists
        from .models import Attendance, Employee
        employee = Employee.objects.get(id=employee_id)
        from datetime import date
        att, created = Attendance.objects.get_or_create(
            employee=employee,
            date=date.today(),
            defaults={"status": status},
        )
        if not created:
            att.status = status
            att.save()
        return JsonResponse({"success": True, "created": created})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

# Export report as CSV
def export_report(request):
    from .models import Attendance
    import csv, io
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["employee_id", "date", "status"])
    for att in Attendance.objects.select_related("employee").all():
        writer.writerow([att.employee.id, att.date, att.status])
    response = HttpResponse(output.getvalue(), content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=attendance_report.csv"
    return response



