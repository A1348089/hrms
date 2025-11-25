from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Count, Q

import csv

from authentication.models import CustomUser

from .models import LeaveRequest, LeaveBalance
from .forms import EditLeaveBalanceForm, LeaveRequestForm


# -------------------- APPLY LEAVE --------------------
@login_required
def apply_leave(request):
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.user = request.user
            leave.save()
            messages.success(request, "Leave request submitted.")
            return redirect('leave:leave_status')
    else:
        form = LeaveRequestForm()
    return render(request, 'leave/apply_leave.html', {'form': form})


# -------------------- LEAVE STATUS --------------------
@login_required
def leave_status(request):
    leaves = LeaveRequest.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'leave/leave_status.html', {'leaves': leaves})


# -------------------- MANAGE LEAVES --------------------
@login_required
def manage_leaves(request):
    if request.user.role not in ['employer', 'hr']:
        messages.error(request, "Access denied.")
        return redirect('dashboard')

    all_leaves = LeaveRequest.objects.filter(user__company=request.user.company).order_by('-created_at')
    return render(request, 'leave/manage_leaves.html', {'leaves': all_leaves})



# -------------------- APPROVE LEAVE --------------------
@login_required
def approve_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id, user__company=request.user.company)

    if leave.status != 'pending':
        messages.info(request, "Leave already processed.")
        return redirect('leave:manage_leaves')

    balance = LeaveBalance.objects.get(user=leave.user)
    days = (leave.end_date - leave.start_date).days + 1

    if getattr(balance, leave.leave_type) >= days:
        setattr(balance, leave.leave_type, getattr(balance, leave.leave_type) - days)
        balance.save()
        leave.status = 'approved'
        leave.save()
        messages.success(request, "Leave approved and balance updated.")
    else:
        messages.error(request, "Not enough leave balance.")

    return redirect('leave:manage_leaves')


# -------------------- REJECT LEAVE --------------------
@login_required
def reject_leave(request, leave_id):
    leave = get_object_or_404(LeaveRequest, id=leave_id, user__company=request.user.company)
    leave.status = 'rejected'
    leave.save()
    messages.info(request, "Leave rejected.")
    return redirect('leave:manage_leaves')


# -------------------- VIEW OWN BALANCE --------------------
# leave/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import LeaveBalance
from leave.models import LeaveRequest  # if used leave tracking is needed
from django.contrib.auth import get_user_model

User = get_user_model()

from django.db.models import Q
from leave.models import LeaveBalance, LeaveRequest
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def leave_balance_view(request):
    query = request.GET.get('q')

    # Employee only sees their own balance
    if request.user.role == 'employee':
        leave_balances = LeaveBalance.objects.filter(user=request.user)
    else:
        leave_balances = LeaveBalance.objects.select_related('user')
        if query:
            leave_balances = leave_balances.filter(user__username__icontains=query)

    # Calculate leave stats
    if request.user.role == 'employee':
        leave_requests = LeaveRequest.objects.filter(user=request.user)
    else:
        leave_requests = LeaveRequest.objects.all()

    leave_counts = {
        'approved': leave_requests.filter(status='approved').count(),
        'pending': leave_requests.filter(status='pending').count(),
        'rejected': leave_requests.filter(status='rejected').count(),
    }

    # Inject used leave counts into each balance object
    for balance in leave_balances:
        approved_leaves = LeaveRequest.objects.filter(user=balance.user, status='approved')

        balance.sick_used = approved_leaves.filter(leave_type='sick').count()
        balance.casual_used = approved_leaves.filter(leave_type='casual').count()
        balance.earned_used = approved_leaves.filter(leave_type='earned').count()
        balance.used = balance.sick_used + balance.casual_used + balance.earned_used
        balance.total = balance.sick + balance.casual + balance.earned

    return render(request, 'leave/leave_balance.html', {
        'balances': leave_balances,
        'leave_counts': leave_counts,
        'query': query or ''
    })


# -------------------- EDIT LEAVE BALANCE (HR/EMPLOYER) --------------------
@login_required
def edit_leave_balance(request, user_id):
    if request.user.role != 'employer':
        messages.error(request, "Access denied.")
        return redirect('dashboard')

    balance = get_object_or_404(LeaveBalance, user__id=user_id, user__company=request.user.company)

    if request.method == 'POST':
        form = EditLeaveBalanceForm(request.POST, instance=balance)
        if form.is_valid():
            form.save()
            messages.success(request, "Leave balance updated.")
            return redirect('leave:all_leave_balances')
    else:
        form = EditLeaveBalanceForm(instance=balance)

    return render(request, 'leave/edit_leave_balance.html', {'form': form, 'balance': balance})


# -------------------- ALL LEAVE BALANCES (DASHBOARD VIEW) --------------------
from django.db.models import Q, Count
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import LeaveBalance, LeaveRequest
from authentication.models import CustomUser  # Adjust import based on your setup

from .models import LeaveBalance, LeaveRequest

from django.db.models import Q

def all_leave_balances(request):
    user = request.user
    query = request.GET.get('q', '')
    role_filter = request.GET.get('role', '')

    users = CustomUser.objects.filter(company=user.company)

    if query:
        users = users.filter(username__icontains=query)

    if role_filter:
        users = users.filter(role=role_filter)

    balances = []

    for u in users:
        try:
            balance = LeaveBalance.objects.get(user=u)
        except LeaveBalance.DoesNotExist:
            continue

        approved_leaves = LeaveRequest.objects.filter(user=u, status='approved')
        sick_used = sum((l.end_date - l.start_date).days + 1 for l in approved_leaves.filter(leave_type='sick'))
        casual_used = sum((l.end_date - l.start_date).days + 1 for l in approved_leaves.filter(leave_type='casual'))
        earned_used = sum((l.end_date - l.start_date).days + 1 for l in approved_leaves.filter(leave_type='earned'))

        total_allocated = balance.sick + balance.casual + balance.earned
        total_used = sick_used + casual_used + earned_used

        def usage(percent, total):
            return int((percent / total) * 100) if total > 0 else 0

        balances.append({
            'user': u,
            'sick': balance.sick,
            'sick_used': sick_used,
            'sick_percent': usage(sick_used, balance.sick),
            'casual': balance.casual,
            'casual_used': casual_used,
            'casual_percent': usage(casual_used, balance.casual),
            'earned': balance.earned,
            'earned_used': earned_used,
            'earned_percent': usage(earned_used, balance.earned),
            'total': total_allocated,
            'used': total_used,
            'total_percent': usage(total_used, total_allocated),
        })

    leave_counts = {
        'approved': LeaveRequest.objects.filter(user__in=users, status='approved').count(),
        'pending': LeaveRequest.objects.filter(user__in=users, status='pending').count(),
        'rejected': LeaveRequest.objects.filter(user__in=users, status='rejected').count(),
    }

    return render(request, 'leave/all_leave_balances.html', {
        'balances': balances,
        'leave_counts': leave_counts,
        'query': query,
        'role_filter': role_filter,
    })

# -------------------- VIEW LEAVE BALANCE (HR/EMPLOYER) --------------------

# -------------------- EXPORT CSV --------------------
@login_required
def export_csv(request):
    if request.user.role != 'employer':
        return redirect('dashboard')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="leave_balances.csv"'

    writer = csv.writer(response)
    writer.writerow(['Username', 'Sick', 'Casual', 'Earned'])

    for balance in LeaveBalance.objects.filter(user__company=request.user.company):
        writer.writerow([balance.user.username, balance.sick, balance.casual, balance.earned])

    return response

from django.http import HttpResponse

@login_required
def export_pdf(request):
    # Dummy response
    return HttpResponse("PDF export functionality not implemented yet.", content_type='text/plain')


# leave/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from authentication.models import CustomUser  # Adjust import based on your setup

@login_required
def employee_hr_list(request):
    company = request.user.company
    employees = CustomUser.objects.filter(company=company, role='employee')
    hrs = CustomUser.objects.filter(company=company, role='hr')
    return render(request, 'leave/employee_hr_list.html', {
        'employees': employees,
        'hrs': hrs
    })



@login_required
def employee_records_view(request):
    if request.user.role != 'hr':
        messages.error(request, "Access denied.")
        return redirect('dashboard')

    employees = CustomUser.objects.filter(company=request.user.company, role='employee')
    return render(request, 'leave/employee_records.html', {'employees': employees})


from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import LeaveRequest

@login_required
def my_leaves(request):
    # Fetch leave requests specific to the logged-in user
    user_leaves = LeaveRequest.objects.filter(user=request.user).order_by('-start_date')
    return render(request, 'leave/my_leaves.html', {'leaves': user_leaves})

