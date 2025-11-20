from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.db.models import Count
from .models import AttendanceRecord
from django.db.models import Q

# ------------------------------
# Helper: classes_needed
# ------------------------------
def classes_needed(attended, total, target):
    """
    Calculate minimum number of future classes the student must attend to reach `target`.

    Formula:
        (attended + x) / (total + x) >= target
    Solving for x gives:
        x >= (target * total - attended) / (1 - target)

    Behavior:
    - If current attendance already meets or exceeds target, return 0.
    - Otherwise return int(x) + 1 (per requirement).
    - Defensive: if inputs are invalid, return 0 to avoid breaking the UI.
    """
    try:
        attended = int(attended)
        total = int(total)
        target = float(target)
    except (TypeError, ValueError):
        return 0

    # Avoid division by zero for target == 1.0
    if target >= 1.0:
        return 0

    numerator = target * total - attended
    denom = 1.0 - target

    if numerator <= 0:
        return 0

    x = numerator / denom
    return int(x) + 1


# ------------------------------
# DASHBOARD VIEW
# ------------------------------
def dashboard(request):
    """
    Dashboard view - aggregates overall and per-subject attendance and
    computes how many more classes are needed to reach a target (75%).

    Context additions:
      - overall_needed: int
      - subject_required: list of dicts {subject, present, total, percent, required}
      - subject_counts: kept for compatibility with existing template parts
    """
    # If user is authenticated, scope to that user's records; otherwise use all records
    if request.user.is_authenticated:
        records_qs = AttendanceRecord.objects.filter(user=request.user)
    else:
        records_qs = AttendanceRecord.objects.all()

    # Overall present/absent
    status_counts = records_qs.values("status").annotate(total=Count("status"))
    present = next((x["total"] for x in status_counts if x["status"] == "Present"), 0)
    absent = next((x["total"] for x in status_counts if x["status"] == "Absent"), 0)

    # Subject-wise aggregation
    subject_data = records_qs.values("subject").annotate(
        total=Count("id"),
        present_count=Count("id", filter=Q(status="Present")),
    )

    subject_counts = []
    subject_required = []
    TARGET = 0.75

    for s in subject_data:
        total_subj = s["total"]
        present_subj = s["present_count"]

        if total_subj > 0:
            percent_subj = round((present_subj / total_subj) * 100, 2)
        else:
            percent_subj = 0.0

        required = classes_needed(present_subj, total_subj, TARGET)

        subject_counts.append({
            "subject": s["subject"],
            "percent": percent_subj,
        })

        subject_required.append({
            "subject": s["subject"],
            "present": present_subj,
            "total": total_subj,
            "percent": percent_subj,
            "required": required,
        })

    # Overall percentage
    total = present + absent
    if total > 0:
        percent = round((present / total) * 100, 2)
    else:
        percent = 0.0

    overall_needed = classes_needed(present, total, TARGET)

    return render(request, "attendance/dashboard.html", {
        "present": present,
        "absent": absent,
        "subject_counts": subject_counts,
        "percent": percent,
        "overall_needed": overall_needed,
        "subject_required": subject_required,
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
