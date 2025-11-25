from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Attendance

# Employee: View own attendance
@login_required
def my_attendance(request):
    attendance = Attendance.objects.filter(user=request.user).order_by('-date')
    return render(request, 'attendance/my_attendance.html', {'attendance': attendance})

# Employee: Mark clock-in/clock-out
@login_required
def mark_attendance(request):
    today = timezone.now().date()
    now = timezone.now().time()
    attendance, created = Attendance.objects.get_or_create(user=request.user, date=today)

    if not attendance.clock_in:
        attendance.clock_in = now
    elif not attendance.clock_out:
        attendance.clock_out = now

    attendance.save()
    return redirect('attendance:my_attendance')

# HR/Admin/Employer: Manage all attendance
@login_required
def manage_attendance(request):
    if not request.user.groups.filter(name__in=['admin', 'hr', 'employer']).exists():
        return redirect('dashboard')

    attendance_records = Attendance.objects.all().order_by('-date')
    return render(request, 'attendance/manage_attendance.html', {'attendance_records': attendance_records})
