from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render

from .forms import ContactForm

FAQ = [
    ("Si mund të porosis?",
     "Shtoni librat në shportë, hapni shportën dhe plotësoni emrin, telefonin dhe "
     "adresën. Nuk keni nevojë të hapni llogari."),
    ("Si paguaj?",
     "Paguani cash kur merrni librat. Pagesa në dorëzim është e vetmja mënyrë pagese, "
     "kështu që nuk ju kërkojmë kurrë të dhëna karte."),
    ("Sa kushton transporti?",
     "Transporti nuk llogaritet. Paguani vetëm çmimin e librave."),
    ("Pse më duhet të jap numrin e telefonit?",
     "Korrieri ju telefonon para se të vijë, që të sigurohet që jeni aty."),
    ("Si ta anuloj porosinë?",
     "Hapni faqen Anulo porosinë (lidhja është edhe te konfirmimi i porosisë) dhe shkruani "
     "kodin e porosisë dhe emailin. Mund ta anuloni derisa porosia të mos jetë dërguar. "
     "Pas kësaj, na kontaktoni."),
    ("Libri që dua nuk ka stok. Çfarë bëj?",
     "Na shkruani me formularin më lart dhe do t'ju njoftojmë kur të vijë sërish."),
]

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
    return render(request, "contact/contact.html",
            {"form": form, "sent": sent, "faq": FAQ})
