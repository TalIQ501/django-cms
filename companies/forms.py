from django import forms

from .models import Company

class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company

        fields = [
            'name',
            'abbr',
            'status'
        ]

        widgets={
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placehoder': 'Company Name'
            }),
            'abbr': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Company Abbreviation',
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            })
        }