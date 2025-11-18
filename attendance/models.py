from django.db import models
from django.contrib.auth.models import User

class AttendanceRecord(models.Model):
    SUBJECT_CHOICES = [
        ("Math", "Math"),
        ("English", "English"),
        ("Science", "Science"),
        ("History", "History"),
        ("Geography", "Geography"),
    ]

    STATUS_CHOICES = [
        ("Present", "Present"),
        ("Absent", "Absent"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    subject = models.CharField(max_length=100, choices=SUBJECT_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.subject} - {self.date}"
