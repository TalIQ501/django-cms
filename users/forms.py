from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import Group

from .models import User

from complaints.models import ComplaintCategory

class UserCreateForm(UserCreationForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.exclude(name='System'),
        required=True
    )
    active_category = forms.ModelChoiceField(
        queryset=ComplaintCategory.objects.all(),
        required=False,
        label='Active Category'
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = [
            'username',
            'email',
            'initiator_company',
            'office_allocation'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({ "class": "form-select" })
            else:
                field.widget.attrs.update({ "class": "form-control" })


    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')

        if role and role.name == 'Initiator' and not cleaned_data.get('office_allocation'):
            self.add_error('office_allocation', 'Office Allocation is required for initiators')

        return cleaned_data

    def save(self, commit = True):
        user = super().save(commit=commit)
        if commit:
            user.groups.set([self.cleaned_data['role']])
        return user
    
class UserUpdateForm(forms.ModelForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.exclude(name='System'),
        required=True
    )
    active_category = forms.ModelChoiceField(
        queryset=ComplaintCategory.objects.all(),
        required=False,
        label='Active Category'
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'initiator_company',
            'office_allocation'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            if isinstance(field.widget, (forms.Select, forms.SelectMultiple)):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})

        if self.instance and self.instance.pk:
            current_group = self.instance.groups.first()
            if current_group:
                self.fields['role'].initial = current_group.pk

            current_category = ComplaintCategory.objects.filter(active_user=self.instance).first()
            if current_category:
                self.fields['active_category'].initial = current_category.pk

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')

        if role and role.name == 'Initiator' and not cleaned_data.get('office_allocation'):
            self.add_error('office_allocation', 'Office Allocation is required for initiators')

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.groups.set([self.cleaned_data['role']])
        return user

class LoginForm(AuthenticationForm):
    def __init__(self, request = ..., *args, **kwargs):
        super().__init__(request, *args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({
                "class": "form-control"
            })