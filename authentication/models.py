import random
import string
from datetime import date
from django.contrib.auth.models import AbstractUser
from django.db import models

def generate_user_code():
    return 'USR-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

ROLE_CHOICES = (
    ('admin', 'Admin'),
    ('employer', 'Employer'),
    ('hr', 'HR'),
    ('employee', 'Employee'),
    ('free_user', 'Free User'),
)

class Company(models.Model):
    name = models.CharField(max_length=255)
    company_code = models.CharField(max_length=10, unique=True, default='', editable=False)
    

    def save(self, *args, **kwargs):
        if not self.company_code:
            self.company_code = 'CMP-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='free_user')
    company = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employees' ) # 👈 Add this line
    # company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True)
    user_code = models.CharField(max_length=10, unique=True, editable=False)
    is_verified = models.BooleanField(default=False)

    # Extra profile fields
    employee_id = models.CharField(max_length=20, null=True, blank=True)
    contact_no = models.CharField(max_length=15, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    joining_date = models.DateField(null=True, blank=True)
    total_experience_years = models.FloatField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.user_code:
            self.user_code = generate_user_code()
        super().save(*args, **kwargs)

    def experience_in_company(self):
        if self.joining_date:
            delta = date.today() - self.joining_date
            return round(delta.days / 365, 2)
        return None

    def __str__(self):
        return f"{self.username} ({self.role})"
