from django.shortcuts import render, redirect
from .forms import CompanyCreationForm, JoinCompanyForm
from .models import Company
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def create_company(request):
    if request.user.role != 'employer':
        messages.error(request, "Only employers can create companies.")
        return redirect('role_based_redirect')

    if request.method == 'POST':
        form = CompanyCreationForm(request.POST)
        if form.is_valid():
            company = form.save(commit=False)
            company.created_by = request.user
            company.save()

            # Link user to this company
            request.user.company = company
            request.user.is_verified = True
            request.user.save()

            messages.success(request, f"Company '{company.name}' created! Code: {company.company_code}")
            return redirect('employer_dashboard')
    else:
        form = CompanyCreationForm()

    return render(request, 'company/create_company.html', {'form': form})


from django.shortcuts import get_object_or_404
from authentication.models import CustomUser  # or use get_user_model()
from .models import Company

@login_required
def join_company(request):
    if request.user.company:
        messages.info(request, "You already belong to a company.")
        return redirect('role_based_redirect')

    if request.method == 'POST':
        form = JoinCompanyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['company_code']
            try:
                company = Company.objects.get(company_code=code)
                request.user.company = company
                request.user.role = request.user.role or 'employee'  # default role if none
                request.user.is_verified = False  # wait for employer approval
                request.user.save()

                messages.success(request, f"Request to join {company.name} submitted.")
                return redirect('role_based_redirect')

            except Company.DoesNotExist:
                form.add_error('company_code', "Invalid company code.")

    else:
        form = JoinCompanyForm()

    return render(request, 'company/join_company.html', {'form': form})

from authentication.models import CustomUser

@login_required
def pending_requests(request):
    if request.user.role != 'employer':
        messages.error(request, "Access denied.")
        return redirect('role_based_redirect')

    company = request.user.company
    pending_users = CustomUser.objects.filter(company=company, is_verified=False)

    return render(request, 'company/pending_requests.html', {'pending_users': pending_users})


@login_required
def approve_user(request, user_id):
    if request.user.role != 'employer':
        messages.error(request, "Access denied.")
        return redirect('role_based_redirect')

    user_to_approve = get_object_or_404(CustomUser, id=user_id, company=request.user.company)
    user_to_approve.is_verified = True
    user_to_approve.save()

    messages.success(request, f"{user_to_approve.username} has been approved.")
    return redirect('pending_requests')


@login_required
def reject_user(request, user_id):
    if request.user.role != 'employer':
        messages.error(request, "Access denied.")
        return redirect('role_based_redirect')

    user_to_reject = get_object_or_404(CustomUser, id=user_id, company=request.user.company)
    user_to_reject.company = None
    user_to_reject.role = 'free_user'
    user_to_reject.is_verified = False
    user_to_reject.save()

    messages.info(request, f"{user_to_reject.username} has been rejected and reset to free user.")
    return redirect('pending_requests')

