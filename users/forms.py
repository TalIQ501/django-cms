from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import Group

from .models import User

class UserCreateForm(UserCreationForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.exclude(name='System'),
        required=True
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = [
            'username',
            'email',
            'first_name',
            'department'
        ]

    def save(self, commit = True):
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