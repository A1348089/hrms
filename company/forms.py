from django import forms
from .models import Company

class CompanyCreationForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Company Name'}),
        }

class JoinCompanyForm(forms.Form):
    company_code = forms.CharField(max_length=20, label='Enter Company Code')

