from django.db import models
from django.contrib.auth import get_user_model
import random
import string

User = get_user_model()

def generate_company_code():
    return 'CMP-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

class Company(models.Model):
    name = models.CharField(max_length=255)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='companies')
    company_code = models.CharField(max_length=20, unique=True, default=generate_company_code)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.company_code})"
