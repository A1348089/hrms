from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def root_redirect(request):
    return redirect('login')  # This must match the name='login' in your URL patterns

urlpatterns = [
    path('', root_redirect),  # Redirect base URL to login
    path('admin/', admin.site.urls),
    path('auth/', include('authentication.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('company/', include('company.urls')),
    path('leave/', include('leave.urls')),
    path('payroll/', include('payroll.urls', namespace='payroll')),
    path('attendance/', include('attendance.urls', namespace='attendance')),

]
