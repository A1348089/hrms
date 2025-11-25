from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from .models import Payslip
from authentication.models import CustomUser
from datetime import datetime
from weasyprint import HTML
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from django.conf import settings
import csv

# Dashboard home
@login_required
def payroll_home(request):
    return render(request, 'payroll/coming_soon.html')

# List all payslips
@login_required
def payroll_list(request):
    if request.user.role not in ['admin', 'employer', 'hr']:
        return render(request, '403.html', status=403)
    payslips = Payslip.objects.filter(user__company=request.user.company)
    return render(request, 'payroll/payroll_list.html', {'payslips': payslips})

# Payslip detail view
@login_required
def payslip_detail(request, payslip_id):
    payslip = get_object_or_404(Payslip, id=payslip_id, user__company=request.user.company)
    return render(request, 'payroll/payslip_detail.html', {'payslip': payslip})

# Generate a new payslip
@login_required
def generate_payslip(request):
    if request.user.role not in ['admin', 'employer', 'hr']:
        return render(request, '403.html', status=403)

    employees = CustomUser.objects.filter(company=request.user.company, role='employee')

    if request.method == 'POST':
        user_id = request.POST.get('user')
        salary_month_str = request.POST.get('salary_month')
        try:
            basic_pay = float(request.POST.get('basic_pay', 0))
            hra = float(request.POST.get('hra', 0))
            allowances = float(request.POST.get('allowances', 0))
            deductions = float(request.POST.get('deductions', 0))
        except ValueError:
            messages.error(request, '⚠️ Invalid numeric values.')
            return redirect('payroll:generate')

        try:
            salary_month = datetime.strptime(salary_month_str, '%Y-%m')
        except ValueError:
            messages.error(request, '⚠️ Invalid salary month.')
            return redirect('payroll:generate')

        net_salary = basic_pay + hra + allowances - deductions

        Payslip.objects.create(
            user=CustomUser.objects.get(id=user_id),
            salary_month=salary_month,
            basic_pay=basic_pay,
            hra=hra,
            allowances=allowances,
            deductions=deductions,
            net_salary=net_salary,
        )
        messages.success(request, '✅ Payslip generated.')
        return redirect('payroll:payroll_list')

    return render(request, 'payroll/generate_payslip.html', {'employees': employees})

# Single PDF download
@login_required
def download_payslip_pdf(request, payslip_id):
    payslip = get_object_or_404(Payslip, id=payslip_id)

    if request.user != payslip.user and request.user.role not in ['admin', 'hr', 'employer']:
        return render(request, '403.html', status=403)

    html_string = render_to_string('payroll/payslip_pdf.html', {'payslip': payslip})
    pdf_file = HTML(string=html_string, base_url=settings.STATIC_ROOT).write_pdf()

    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="payslip_{payslip.id}.pdf"'
    return response

# Single CSV download
@login_required
def download_payslip_csv(request, payslip_id):
    payslip = get_object_or_404(Payslip, id=payslip_id)

    if request.user != payslip.user and request.user.role not in ['admin', 'hr', 'employer']:
        return render(request, '403.html', status=403)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="payslip_{payslip.id}.csv"'

    writer = csv.writer(response)
    writer.writerow(['Employee', 'Salary Month', 'Basic Pay', 'HRA', 'Allowances', 'Deductions', 'Net Salary'])
    writer.writerow([
        payslip.user.username,
        payslip.salary_month.strftime('%Y-%m'),
        payslip.basic_pay,
        payslip.hra,
        payslip.allowances,
        payslip.deductions,
        payslip.net_salary
    ])
    return response

# Bulk PDF download
@login_required
def download_payslips_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="payslips.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    p.setFont("Helvetica", 12)
    y = 800

    payslips = Payslip.objects.filter(user__company=request.user.company)
    p.drawString(50, y, "Payslips")
    y -= 30

    for ps in payslips:
        line = f"{ps.user.username} | {ps.salary_month.strftime('%B %Y')} | Net Salary: ₹{ps.net_salary}"
        p.drawString(50, y, line)
        y -= 20
        if y < 50:
            p.showPage()
            y = 800

    p.showPage()
    p.save()
    return response

# Bulk CSV download
@login_required
def download_payslips_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="payslips.csv"'

    writer = csv.writer(response)
    writer.writerow(['Employee', 'Salary Month', 'Basic Pay', 'HRA', 'Allowances', 'Deductions', 'Net Salary'])

    payslips = Payslip.objects.filter(user__company=request.user.company)
    for ps in payslips:
        writer.writerow([
            ps.user.username,
            ps.salary_month.strftime('%Y-%m'),
            ps.basic_pay,
            ps.hra,
            ps.allowances,
            ps.deductions,
            ps.net_salary
        ])
    return response

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Payslip  # Assuming your model is named Payslip

@login_required
def my_payslips(request):
    payslips = Payslip.objects.filter(user=request.user).order_by('-salary_month')
    return render(request, 'payroll/my_payslips.html', {'payslips': payslips})
