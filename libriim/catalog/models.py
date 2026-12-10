from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .utils import normalize


def unique_slug(instance, text):
    """roman, roman-2, roman-3 and so on."""
    base = slugify(normalize(text))[:200] or "x"
    slug, n = base, 2
    others = type(instance).objects.exclude(pk=instance.pk)
    while others.filter(slug=slug).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


class Category(models.Model):
    name = models.CharField("emri", max_length=80, unique=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    image = models.ImageField("foto", upload_to="categories/", blank=True)
    order = models.PositiveIntegerField("renditja", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "kategori"
        verbose_name_plural = "kategoritë"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)


class BookQuerySet(models.QuerySet):
    def visible(self):
        """Books the public may see. Use this in every public view."""
        return self.filter(is_active=True).select_related("category")


class Book(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="books",
        verbose_name="kategoria",
    )
    title = models.CharField("titulli", max_length=200)
    author = models.CharField("autori", max_length=150)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    isbn = models.CharField("ISBN", max_length=20, blank=True)
    description = models.TextField("përshkrimi", blank=True)
    price = models.PositiveIntegerField("çmimi (lekë)")
    stock = models.PositiveIntegerField("stoku", default=0)
    cover = models.ImageField("kopertina", upload_to="covers/", blank=True)
    is_active = models.BooleanField("i dukshëm", default=True)
    created_at = models.DateTimeField("shtuar më", auto_now_add=True)
    # Filled automatically, used only by the search box
    search_text = models.CharField(max_length=400, editable=False)

    objects = BookQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "libër"
        verbose_name_plural = "librat"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        self.search_text = normalize(f"{self.title} {self.author}")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:book_detail", args=[self.slug])
