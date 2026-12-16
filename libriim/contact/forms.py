from django import forms

from orders.forms import BAD_EMAIL, BootstrapMixin

from .models import ContactRequest


class ContactForm(BootstrapMixin, forms.ModelForm):
    # Honeypot: hidden from people, bots tend to fill it
    website = forms.CharField(required=False)

    class Meta:
        model = ContactRequest
        fields = ["name", "email", "subject", "message"]
        labels = {"name": "Emri", "email": "Email",
                  "subject": "Subjekti", "message": "Mesazhi"}
        widgets = {"message": forms.Textarea(attrs={
            "rows": 5, "maxlength": 3000, "minlength": 10,
            "data-min-message": "Mesazhi duhet të ketë të paktën 10 karaktere.",
        })}
        error_messages = {"email": {"invalid": BAD_EMAIL}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style()

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Mesazhi duhet të ketë të paktën 10 karaktere.")
        return message
