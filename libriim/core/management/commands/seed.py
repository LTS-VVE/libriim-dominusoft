"""Fill an empty database with sample data: python manage.py seed"""
from django.core.management.base import BaseCommand

from catalog.models import Book, Category

# category name, book titles. "Kuzhinë" is empty on purpose (wireframe 7).
DATA = {
    "Roman": ["Qyteti i heshtur", "Letra nga deti", "Dimri i fundit",
              "Shtëpia me dritare blu", "Rruga e gjatë", "Hijet e lumit",
              "Vera në Dhërmi", "Kthimi"],
    "Histori": ["Gurët që flasin", "Qytetet e vjetra", "Udhët e tregtisë",
                "Kronika e një porti", "Njerëz dhe kështjella"],
    "Fëmijë": ["Macja që numëronte yje", "Pylli i vogël", "Balona e kuqe",
               "Ariu që s'flinte", "Përralla e shiut"],
    "Shkencë": ["Universi në xhep", "Si mendon makina", "Jeta e qelizës",
                "Numrat rreth nesh"],
    "Poezi": ["Vargje për mbrëmjen", "Fletë vjeshte", "Zëri i malit"],
    "Biografi": ["Mësuesja e fshatit", "Njeriu i hartave"],
    "Shkollë": ["Matematika hap pas hapi", "Gramatika e thjeshtë", "Fizika 10"],
    "Kuzhinë": [],
}

AUTHORS = ["Arta Leka", "Besnik Dema", "Elira Hoxhaj", "Genti Marku",
           "Mira Kola", "Ilir Bardhi", "Teuta Prifti"]


class Command(BaseCommand):
    help = "Add sample categories and books"

    def handle(self, *args, **options):
        if Book.objects.exists():
            self.stdout.write("Books already exist, nothing to do.")
            return

        number = 0
        for order, (name, titles) in enumerate(DATA.items()):
            category = Category.objects.create(name=name, order=order)
            for title in titles:
                number += 1
                Book.objects.create(
                    category=category,
                    title=title,
                    author=AUTHORS[number % len(AUTHORS)],
                    isbn=f"978-000-00-{number:04d}",
                    price=600 + (number % 9) * 150,
                    # one sold out book and one with only 3 copies
                    stock={2: 0, 3: 3}.get(number, 5 + number % 6),
                    description=(f"{title} është një libër shembull. Zëvendësojeni "
                                 "këtë përshkrim nga paneli i administrimit."),
                )
        self.stdout.write(self.style.SUCCESS(f"Added {number} books."))
