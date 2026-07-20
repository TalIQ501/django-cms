from django import forms

from .models import Complaint, ComplaintCategory, ComplaintSubCategory, ComplaintType, ComplaintActionLog, Comment

from users.models import User

class ComplaintCategoryForm(forms.ModelForm):
    class Meta:
        model = ComplaintCategory

        fields = [
            'name',
            'active_user'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Complaint Category'
            }),
            'active_user': forms.Select(attrs={
                'class': 'form-select'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['active_user'].queryset = User.objects.filter(
            groups__name='Coordinator'
        )

class ComplaintSubCategoryForm(forms.ModelForm):
    class Meta:
        model = ComplaintSubCategory

        fields = [
            'name',
            'complaint_category'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Complaint Sub-Category'
            }),
            'complaint_category': forms.Select(attrs={
                'class': 'form-select'
            })
        }

class ComplaintTypeForm(forms.ModelForm):
    class Meta:
        model = ComplaintType

        fields = [
            'name',
            'time_to_complete',
            'complaint_subcategory'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Complaint Type'
            }),
            'time_to_complete': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'complaint_subcategory': forms.Select(attrs={
                'class': 'form-select'
            })
        }

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint

        fields = [
            'description',
            'priority',
            'ext_no',
            'contact_no',
            'office_allocation',
            'complaint_type'
        ]

        widgets = {
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Complaint Description',
                'rows': 3
            }),
            'ext_no': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'contact_no': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'office_allocation': forms.Select(attrs={
                'class': 'form-select'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select',
            }),
        }

class ActionForm(forms.ModelForm):
    class Meta:
        model = ComplaintActionLog
        fields = [
            'action',
            'remarks',
        ]

        widgets = {
            'action': forms.Select(attrs={
                'class': 'form-select'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Remarks',
                'rows': 2
            }),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['action'].choices = [
            ('in_progress', 'IN-PROGRESS'),
            ('on_hold', 'ON-HOLD'),
            ('resolved', 'RESOLVED'),
        ]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = [
            'comment'
        ]

        widgets = {
            'comment': forms.TextInput(attrs={
                'class': 'form-control'
            })
        }