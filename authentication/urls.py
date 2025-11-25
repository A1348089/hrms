from django.urls import path
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordResetView, 
    PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
)
from .views import (
    signup_view,
    join_company,
    role_based_redirect,
    home,
    profile_view,
)

urlpatterns = [
    path('', home, name='home'),
    path('login/', LoginView.as_view(template_name='authentication/login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),

    path('password_reset/', PasswordResetView.as_view(template_name='authentication/password_reset.html'), name='password_reset'),
    path('password_reset/done/', PasswordResetDoneView.as_view(template_name='authentication/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='authentication/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', PasswordResetCompleteView.as_view(template_name='authentication/password_reset_complete.html'), name='password_reset_complete'),

    path('signup/', signup_view, name='signup'),
    path('join-company/', join_company, name='join_company'),
    path('redirect/', role_based_redirect, name='role_based_redirect'),
    path('profile/', profile_view, name='profile'),
    
]
