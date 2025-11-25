from django.urls import path
from .views import employee_dashboard, employer_dashboard, approve_user, free_user_dashboard, hr_dashboard
from .views import dashboard_view
urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('employer/', employer_dashboard, name='employer_dashboard'),
    path('approve/<int:user_id>/', approve_user, name='approve_user'),
    path('hr/', hr_dashboard, name='hr_dashboard'),
    path('employee/', employee_dashboard, name='employee_dashboard'),
    path('free/', free_user_dashboard, name='free_user_dashboard'),
    path('employer/approve/<int:user_id>/', approve_user, name='approve_user'),
    # path('employer/dashboard/', employer_dashboard, name='employer_dashboard'),
]


