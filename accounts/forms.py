from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=60, label="Full name")
    email = forms.EmailField(label="Email address")
    institution = forms.CharField(max_length=150, required=False, label="Institution")

    class Meta:
        model = User
        fields = ("username", "first_name", "email", "institution", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.profile.institution = self.cleaned_data.get("institution", "")
            user.profile.save()
        return user
