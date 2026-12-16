from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (AuthenticationForm, BaseUserCreationForm,
                                       PasswordChangeForm)

from orders.forms import BAD_EMAIL, BootstrapMixin, check_phone

from .models import Profile

User = get_user_model()


class SignupForm(BootstrapMixin, BaseUserCreationForm):
    """Customers sign up with their email. It becomes their username."""
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Emri", "last_name": "Mbiemri", "email": "Email"}
        error_messages = {"email": {"invalid": BAD_EMAIL}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ["first_name", "last_name", "email"]:
            self.fields[name].required = True
        self.style()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ka tashmë një llogari me këtë email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email
        if commit:
            user.save()
        return user


class LoginForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Email ose emri i përdoruesit"
        self.fields["password"].label = "Fjalëkalimi"
        self.style()

    def clean_username(self):
        # customers' usernames are their email in lowercase
        value = self.cleaned_data["username"].strip()
        return value.lower() if "@" in value else value


class UserForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Emri", "last_name": "Mbiemri", "email": "Email"}
        error_messages = {"email": {"invalid": BAD_EMAIL}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.style()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ka tashmë një llogari me këtë email.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        # a customer logs in with their email, so a new email is a new username
        if "@" in user.username:
            user.username = user.email
        if commit:
            user.save()
        return user


class ProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "city", "address"]
        labels = {"phone": "Telefon", "city": "Qyteti", "address": "Adresa"}
        widgets = {"phone": forms.TextInput(attrs={"placeholder": "06X XXX XXXX",
                                                   "data-phone": ""})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        return check_phone(phone) if phone else ""


class StyledPasswordChangeForm(BootstrapMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()
