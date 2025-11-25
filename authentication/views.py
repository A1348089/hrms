import random
import string
from datetime import date
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignupForm, JoinCompanyForm, CustomUserProfileForm
from .models import CustomUser, Company

def home(request):
    if request.user.is_authenticated:
        return redirect('role_based_redirect')
    return redirect('login')

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            role = form.cleaned_data.get('role')
            company_code = form.cleaned_data.get('company_code')
            company_name = form.cleaned_data.get('company_name')

            if role == 'employer':
                if not company_name:
                    messages.error(request, "Please enter a company name to create a new company.")
                    return render(request, 'authentication/signup.html', {'form': form})
                new_company = Company.objects.create(name=company_name)
                user.company = new_company
                user.role = 'employer'
                user.is_verified = True
            elif company_code:
                try:
                    company = Company.objects.get(company_code=company_code)
                    user.company = company
                    user.role = role or 'employee'
                    user.is_verified = False
                except Company.DoesNotExist:
                    messages.error(request, "Invalid company code.")
                    return render(request, 'authentication/signup.html', {'form': form})
            else:
                user.role = 'free_user'
                user.company = None
                user.is_verified = False

            user.save()
            messages.success(request, "Account created! Please log in.")
            return redirect('login')
    else:
        form = SignupForm()
    return render(request, 'authentication/signup.html', {'form': form})

@login_required
def join_company(request):
    if request.user.company:
        messages.warning(request, "You are already part of a company.")
        return redirect('role_based_redirect')

    if request.method == 'POST':
        form = JoinCompanyForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data.get('company_code')
            name = form.cleaned_data.get('company_name')

            try:
                if code:
                    company = Company.objects.get(company_code=code)
                elif name:
                    company = Company.objects.get(name__iexact=name)
                else:
                    messages.error(request, "Enter either company code or name.")
                    return render(request, 'authentication/join_company.html', {'form': form})

                request.user.company = company
                request.user.is_verified = False
                request.user.save()
                messages.success(request, f"Requested to join {company.name}. Awaiting approval.")
                return redirect('role_based_redirect')
            except Company.DoesNotExist:
                messages.error(request, "No company found with given details.")
    else:
        form = JoinCompanyForm()
    return render(request, 'authentication/join_company.html', {'form': form})

@login_required
def role_based_redirect(request):
    role = request.user.role
    if role == 'admin':
        return redirect('/admin/')
    elif role == 'employer':
        return redirect('employer_dashboard')
    elif role == 'hr':
        return redirect('hr_dashboard')
    elif role == 'employee':
        return redirect('employee_dashboard')
    else:
        return redirect('free_user_dashboard')

@login_required
def profile_view(request):
    user = request.user
    experience_in_company = user.experience_in_company()
    total_experience = user.total_experience_years or 0
    if experience_in_company:
        total_experience += experience_in_company

    if request.method == 'POST':
        form = CustomUserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = CustomUserProfileForm(instance=user)

    return render(request, 'authentication/profile.html', {
        'form': form,
        'user_obj': user,
        'experience_in_company': experience_in_company,
        'total_experience': round(total_experience, 2),
    })


# @login_required
# def edit_profile(request):
#     # your logic here
#     return render(request, 'edit_profile.html')
