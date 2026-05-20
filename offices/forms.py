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
                'placehoder': 'Enter company name'
            })
        }

class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building

        fields = [
            'name',
            'address'
        ]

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