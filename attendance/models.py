from django.db import models


class Employee(models.Model):
    name = models.CharField(max_length=100)
    telegram_id = models.CharField(max_length=50, unique=True)
    joined_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name


class Attendance(models.Model):
    STATUS_CHOICES = (
        ("PRESENT", "Present"),
        ("LEAVE", "Leave"),
        ("ABSENT", "Absent"),
    )

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        unique_together = ("employee", "date")


class LeaveBalance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    year = models.IntegerField()
    month = models.IntegerField()

    total_leaves = models.IntegerField(default=4)
    used_leaves = models.IntegerField(default=0)

    def remaining(self):
        return self.total_leaves - self.used_leaves