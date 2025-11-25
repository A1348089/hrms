from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=[('employer', 'Employer'), ('hr', 'HR'), ('employee', 'Employee')],
        required=False
    )
    company_code = forms.CharField(required=False, help_text="Enter company code if joining an existing company")
    company_name = forms.CharField(required=False, help_text="Enter new company name if signing up as employer")

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2', 'role', 'company_code', 'company_name')


class JoinCompanyForm(forms.Form):
    company_code = forms.CharField(required=False, label="Company Code")
    company_name = forms.CharField(required=False, label="Company Name")

    def clean(self):
        cleaned_data = super().clean()
        code = cleaned_data.get('company_code')
        name = cleaned_data.get('company_name')

        if not code and not name:
            raise forms.ValidationError("Please provide either company code or company name.")


class CustomUserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = [
            'profile_pic',
            'employee_id',
            'contact_no',
            'address',
            'joining_date',
            'total_experience_years',
        ]
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date'}),
        }
