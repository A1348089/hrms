from django import forms
from .models import LeaveRequest

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'reason': forms.Textarea(attrs={'rows': 3}),
        }

from django import forms
from .models import LeaveBalance

class LeaveBalanceForm(forms.ModelForm):
    class Meta:
        model = LeaveBalance
        fields = ['sick', 'casual', 'earned']

from django import forms
from .models import LeaveBalance

class EditLeaveBalanceForm(forms.ModelForm):
    class Meta:
        model = LeaveBalance
        fields = ['sick', 'casual', 'earned']
