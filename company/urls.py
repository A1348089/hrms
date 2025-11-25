from django.urls import path
from .views import create_company, join_company


from .views import pending_requests, approve_user, reject_user

urlpatterns = [
    path('create/', create_company, name='create_company'),
    path('join/', join_company, name='join_company'),
    path('pending-requests/', pending_requests, name='pending_requests'),
    path('approve/<int:user_id>/', approve_user, name='approve_user'),
    path('reject/<int:user_id>/', reject_user, name='reject_user'),
]
