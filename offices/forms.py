from django import forms

from .models import Office, OfficeAllocation


class OfficeForm(forms.ModelForm):
    class Meta:
        model = Office
        fields = [
            'office_name',
            'office_no',
            'floor_no',
            'office_status'
        ]

        widgets = {
            'office_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Office name'
            }),
            'office_no': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Office number'
            }),
            'floor_no': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Floor number'
            }),
            'office_status': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Status'
            }),
        }


class OfficeAllocationForm(forms.ModelForm):
    class Meta:
        model = OfficeAllocation
        fields = [
            'office',
            'company',
            'start_date',
            'end_date'
        ]

        widgets = {
            'office': forms.Select(attrs={
                'class': 'form-select',
            }),
            'company': forms.Select(attrs={
                'class': 'form-select',
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }