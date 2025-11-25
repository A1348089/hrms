from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('my/', views.my_attendance, name='my_attendance'),
    path('mark/', views.mark_attendance, name='mark_attendance'),
    path('manage/', views.manage_attendance, name='manage_attendance'),
]
