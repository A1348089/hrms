from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    # Dashboard home
    path('', views.payroll_home, name='home'),

    # Payslip list (for admin/employer/hr) and generation
    path('list/', views.payroll_list, name='payroll_list'),
    path('generate/', views.generate_payslip, name='generate'),

    # Employee self-view of their payslips
    path('my-payslips/', views.my_payslips, name='my_payslips'),

    # Single payslip detail view
    path('payslips/<int:payslip_id>/', views.payslip_detail, name='payslip_detail'),

    # Individual payslip download (PDF/CSV) for both admin and employees
    path('download/pdf/<int:payslip_id>/', views.download_payslip_pdf, name='payslip_download_pdf'),
    path('download/csv/<int:payslip_id>/', views.download_payslip_csv, name='payslip_download_csv'),

    # Alternate URL patterns (optional, for detailed view pages)
    path('payslips/<int:payslip_id>/download/pdf/', views.download_payslip_pdf, name='download_payslip_pdf'),
    path('payslips/<int:payslip_id>/download/csv/', views.download_payslip_csv, name='download_payslip_csv'),

    # Bulk downloads (admin/hr/employer)
    path('download/all/pdf/', views.download_payslips_pdf, name='download_payslips_pdf'),
    path('download/all/csv/', views.download_payslips_csv, name='download_payslips_csv'),
]
