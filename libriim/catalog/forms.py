from django import forms

from .models import Book, Category

SORT_CHOICES = [
    ("new", "Më të rejat"),
    ("price_asc", "Çmimi: nga më i ulëti"),
    ("price_desc", "Çmimi: nga më i larti"),
    ("title", "Titulli: A deri Z"),
    ("year_desc", "Viti: më të rejat"),
]


class BookFilterForm(forms.Form):
    q = forms.CharField(required=False, max_length=100)
    kategoria = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(), to_field_name="slug", required=False
    )
    min = forms.IntegerField(required=False, min_value=0)
    max = forms.IntegerField(required=False, min_value=0)
    stok = forms.BooleanField(required=False)
    isbn = forms.CharField(required=False, max_length=20)
    viti_nga = forms.IntegerField(required=False, min_value=0, max_value=3000)
    viti_deri = forms.IntegerField(required=False, min_value=0, max_value=3000)
    gjuha = forms.MultipleChoiceField(choices=Book.Language.choices, required=False)
    rendit = forms.ChoiceField(choices=SORT_CHOICES, required=False)
