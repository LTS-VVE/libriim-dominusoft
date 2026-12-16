import re

from django import forms

from .models import Order

REQUIRED = {"required": "Kjo fushë është e detyrueshme."}
BAD_EMAIL = "Shkruani një email të vlefshëm."
BAD_PHONE = "Shkruani një numër telefoni të vlefshëm."


def check_phone(value):
    """Albanian numbers: 06X XXX XXXX, 04 XXX XXXX, +355 ... Returns it without spaces."""
    phone = re.sub(r"[\s().\-/]", "", value)
    if not re.fullmatch(r"(\+355|00355|0)\d{8,9}", phone):
        raise forms.ValidationError(BAD_PHONE)
    return phone


class BootstrapMixin:
    """Adds Bootstrap classes, including the red border on errors."""

    def style(self):
        # messages must be set before self.errors triggers validation
        for field in self.fields.values():
            field.error_messages.update(REQUIRED)
        for name, field in self.fields.items():
            css = "form-control"
            if self.is_bound and name in self.errors:
                css += " is-invalid"
            field.widget.attrs["class"] = css


class CheckoutForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["first_name", "last_name", "email", "phone",
                  "city", "address", "note"]
        labels = {
            "first_name": "Emri", "last_name": "Mbiemri", "email": "Email",
            "phone": "Telefon", "city": "Qyteti", "address": "Adresa",
            "note": "Shënim për dorëzimin (opsionale)",
        }
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "emri@shembull.al"}),
            "phone": forms.TextInput(attrs={"placeholder": "06X XXX XXXX", "data-phone": ""}),
            "note": forms.Textarea(attrs={"rows": 3, "maxlength": 500}),
        }
        error_messages = {"email": {"invalid": BAD_EMAIL}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()

    def clean_phone(self):
        return check_phone(self.cleaned_data["phone"])


class TrackForm(BootstrapMixin, forms.Form):
    code = forms.CharField(
        label="Kodi i porosisë", max_length=20,
        widget=forms.TextInput(attrs={"placeholder": "LI-2026-0001"}),
    )
    email = forms.EmailField(label="Emaili që përdorët në porosi",
                             error_messages={"invalid": BAD_EMAIL})

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()


class CancelForm(BootstrapMixin, forms.Form):
    code = forms.CharField(
        label="Kodi i porosisë", max_length=20,
        widget=forms.TextInput(attrs={"placeholder": "LI-2026-0001"}),
    )
    email = forms.EmailField(label="Email", error_messages={"invalid": BAD_EMAIL})
    reason = forms.CharField(
        label="Arsyeja (opsionale)", required=False, max_length=500,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()
