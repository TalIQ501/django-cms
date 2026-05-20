from django import forms

from .models import OfficeType, Office, Building, OfficeAllocation

class OfficeTypeForm(forms.ModelForm):
    class Meta:
        model = OfficeType

        fields = [
            'name'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placehoder': 'Enter office type'
            })
        }

class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ['name', 'address']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Building name'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Full address',
                'rows': 3
            })
        }

class OfficeForm(forms.ModelForm):
    class Meta:
        model = Office
        fields = [
            'office_no',
            'floor_no',
            'office_status',
            'office_type',
            'building'
        ]

        widgets = {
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
            'office_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'building': forms.Select(attrs={
                'class': 'form-select'
            }),
        }