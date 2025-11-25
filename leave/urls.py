from django.urls import path
from . import views

app_name = 'leave'  # Enables namespacing like 'leave:apply_leave'

urlpatterns = [
    path('apply/', views.apply_leave, name='apply_leave'),
    path('status/', views.leave_status, name='leave_status'),
    path('manage/', views.manage_leaves, name='manage_leaves'),
    
    path('approve/<int:leave_id>/', views.approve_leave, name='approve_leave'),
    path('reject/<int:leave_id>/', views.reject_leave, name='reject_leave'),

    path('balance/', views.leave_balance_view, name='leave_balance'),
    path('balance/edit/<int:user_id>/', views.edit_leave_balance, name='edit_leave_balance'),
    path('balance/all/', views.all_leave_balances, name='all_leave_balances'),
    path('balance/export/csv/', views.export_csv, name='export_csv'),
    path('balance/export/pdf/', views.export_pdf, name='export_pdf'),

    path('employee-hr-list/', views.employee_hr_list, name='employee_hr_list'),  
    path('employee-records/', views.employee_records_view, name='employee_records'),

    # ✅ Add this for employee's own leave view
    path('my-leaves/', views.my_leaves, name='my_leaves'),
]
