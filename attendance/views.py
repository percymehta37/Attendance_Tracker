from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db.models import Count
from .models import AttendanceRecord
from django.db.models import Q

# ------------------------------
# DASHBOARD VIEW
# ------------------------------
def dashboard(request):
    status_counts = AttendanceRecord.objects.values("status").annotate(total=Count("status"))

    present = next((x["total"] for x in status_counts if x["status"] == "Present"), 0)
    absent = next((x["total"] for x in status_counts if x["status"] == "Absent"), 0)

    subject_counts = AttendanceRecord.objects.values("subject").annotate(total=Count("subject"))
    #hiii
    subject_data = AttendanceRecord.objects.values("subject").annotate(
        total=Count("id"),
        present_count=Count("id", filter=Q(status="Present")),
    )

    subject_counts = []
    for s in subject_data:
        total_subj = s["total"]
        present_subj = s["present_count"]

        if total_subj > 0:
            percent_subj = round((present_subj / total_subj) * 100, 2)
        else:
            percent_subj = 0

        subject_counts.append({
            "subject": s["subject"],
            "percent": percent_subj,
        })
    #hiiii
    total = present + absent
    if total > 0:
        percent = round((present / total) * 100, 2)
    else:
        percent = 0
    return render(request, "attendance/dashboard.html", {
        "present": present,
        "absent": absent,
        "subject_counts": subject_counts,
        "percent": percent,
    })


# ------------------------------
# ATTENDANCE LIST
# ------------------------------
def attendance_list(request):
    records = AttendanceRecord.objects.all().order_by("-date")
    users = User.objects.all()

    return render(request, "attendance/attendance_list.html", {
        "records": records,
        "users": users
    })


# ------------------------------
# ADD ATTENDANCE
# ------------------------------
def add_attendance(request):
    users = User.objects.all()

    if request.method == "POST":
        user_id = request.POST.get("user")
        date = request.POST.get("date")
        subject = request.POST.get("subject")
        status = request.POST.get("status")

        AttendanceRecord.objects.create(
            user_id=user_id,
            date=date,
            subject=subject,
            status=status,
        )

        return redirect("attendance_list")

    return render(request, "attendance/add_attendance.html", {
        "users": users
    })


# ------------------------------
# EDIT ATTENDANCE
# ------------------------------
def edit_attendance(request, pk):
    record = get_object_or_404(AttendanceRecord, pk=pk)

    if request.method == "POST":
        record.date = request.POST.get("date")
        record.subject = request.POST.get("subject")
        record.status = request.POST.get("status")
        record.save()

        return redirect("attendance_list")

    return render(request, "attendance/edit_attendance.html", {
        "record": record
    })


# ------------------------------
# DELETE ATTENDANCE
# ------------------------------
def delete_attendance(request, pk):
    record = get_object_or_404(AttendanceRecord, pk=pk)

    if request.method == "POST":
        record.delete()
        return redirect("attendance_list")

    return render(request, "attendance/delete_attendance.html", {
        "record": record
    })
