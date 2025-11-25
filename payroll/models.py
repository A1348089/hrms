from django.db import models
from authentication.models import CustomUser

class Payslip(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    salary_month = models.DateField()
    basic_pay = models.DecimalField(max_digits=10, decimal_places=2)
    hra = models.DecimalField(max_digits=10, decimal_places=2)
    allowances = models.DecimalField(max_digits=10, decimal_places=2)
    deductions = models.DecimalField(max_digits=10, decimal_places=2)
    net_salary = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payslip for {self.user.username} - {self.salary_month.strftime('%B %Y')}"
