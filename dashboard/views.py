# from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from authentication.models import CustomUser
from django.contrib import messages

# from django.contrib import messages

@login_required
def employer_dashboard(request):
    if request.user.role != 'employer':
        messages.error(request, "Access denied.")
        return redirect('login')

    pending_users = CustomUser.objects.filter(
        company=request.user.company,
        is_verified=False
    ).exclude(role='employer')

    return render(request, 'dashboard/employer_dashboard.html', {
        'pending_users': pending_users
    })



from django.views.decorators.http import require_POST

@require_POST
@login_required
def approve_user(request, user_id):
    if request.user.role != 'employer':
        return redirect('role_based_redirect')

    user = get_object_or_404(CustomUser, id=user_id, company=request.user.company)
    user.is_verified = True
    user.save()
    return redirect('employer_dashboard')



@login_required
def hr_dashboard(request):
    if request.user.role != 'hr':
        return redirect('login')
    return render(request, 'dashboard/hr_dashboard.html')

@login_required
def employee_dashboard(request):
    if request.user.role != 'employee':
        return redirect('login')
    return render(request, 'dashboard/employee_dashboard.html')

@login_required
def free_user_dashboard(request):
    if request.user.role != 'free_user':
        return redirect('login')
    return render(request, 'dashboard/free_user_dashboard.html')

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def dashboard_view(request):
    user = request.user
    role = user.role

    if role == 'employer':
        return render(request, 'dashboard/employer_dashboard.html')
    elif role == 'hr':
        return render(request, 'dashboard/hr_dashboard.html')
    elif role == 'employee':
        return render(request, 'dashboard/employee_dashboard.html')
    else:
        return render(request, 'dashboard/free_user_dashboard.html')
