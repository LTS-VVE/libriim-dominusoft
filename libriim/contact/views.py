from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render

from .forms import ContactForm


def contact(request):
    form = ContactForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        if not form.cleaned_data["website"]:
            msg = form.save()
            EmailMessage(
                subject=f"Kontakt: {msg.subject}",
                body=f"Nga {msg.name} <{msg.email}>\n\n{msg.message}",
                to=[settings.SHOP["email"]],
                reply_to=[msg.email],
            ).send(fail_silently=True)
        # redirect so refreshing the page does not send twice
        request.session["contact_sent"] = True
        return redirect("contact:contact")

    sent = request.session.pop("contact_sent", False)
    return render(request, "contact/contact.html", {"form": form, "sent": sent})
