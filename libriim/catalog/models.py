from django.db import models
from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image

from .utils import normalize
from .validators import validate_image_size, validate_image_type

def unique_slug(instance, text):
    """Make a slug no other row uses: roman, roman-2, roman-3."""
    base = slugify(normalize(text))[:200] or "x"
    slug, n = base, 2
    others = type(instance).objects.exclude(pk=instance.pk)
    while others.filter(slug=slug).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug

class Category(models.Model):
    name = models.CharField("emri", max_length=80, unique=True)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    image = models.ImageField("foto", upload_to="categories/", blank=True,
                              validators=[validate_image_type, validate_image_size])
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


class Author(models.Model):
    name = models.CharField("emri", max_length=150, unique=True)
    bio = models.TextField("biografia", blank=True)
    photo = models.ImageField("foto", upload_to="authors/", blank=True,
                              validators=[validate_image_type, validate_image_size])

    class Meta:
        ordering = ["name"]
        verbose_name = "autor"
        verbose_name_plural = "autorët"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:author_detail", args=[self.pk])
        

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # a renamed author must still be found by the search box
        for book in self.books.all():
            Book.objects.filter(pk=book.pk).update(search_text=book.build_search_text())


class Publisher(models.Model):
    name = models.CharField("emri", max_length=150, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "botues"
        verbose_name_plural = "botuesit"

    def __str__(self):
        return self.name


class BookQuerySet(models.QuerySet):
    def visible(self):
        """Books the public may see. Use this in every public view."""
        return (self.filter(is_active=True)
                .select_related("category", "publisher")
                .prefetch_related("authors"))


class Book(models.Model):
    class Language(models.TextChoices):
        ALBANIAN = "sq", "Shqip"
        ENGLISH = "en", "Anglisht"
        ITALIAN = "it", "Italisht"
        FRENCH = "fr", "Frëngjisht"
        GERMAN = "de", "Gjermanisht"
        OTHER = "other", "Tjetër"

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="books",
        verbose_name="kategoria",
    )
    title = models.CharField("titulli", max_length=200)
    authors = models.ManyToManyField(Author, related_name="books",
                                     verbose_name="autorët")
    publisher = models.ForeignKey(
        Publisher, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="books", verbose_name="botuesi",
    )
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    isbn = models.CharField("ISBN", max_length=20, blank=True)
    year = models.PositiveSmallIntegerField("viti", null=True, blank=True)
    language = models.CharField("gjuha", max_length=5, choices=Language,
                                default=Language.ALBANIAN)
    description = models.TextField("përshkrimi", blank=True)
    price = models.DecimalField("çmimi (lekë)", max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField("stoku", default=0)
    cover = models.ImageField(
        "kopertina", upload_to="covers/", blank=True,
        validators=[validate_image_type, validate_image_size],
        help_text="JPG, PNG ose WebP, deri në 2 MB.",
    )
    is_active = models.BooleanField("i dukshëm", default=True)
    is_featured = models.BooleanField(
        "i përzgjedhur", default=False,
        help_text="Shfaqet te 'Të përzgjedhurat' në faqen kryesore.",
    )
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

    @property
    def author_names(self):
        return ", ".join(a.name for a in self.authors.all())

    def build_search_text(self):
        names = self.author_names if self.pk else ""
        return normalize(f"{self.title} {names}")[:400]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        self.search_text = self.build_search_text()
        super().save(*args, **kwargs)
        self.shrink_cover()
    
    def shrink_cover(self, max_size=(600, 900)):
        if not self.cover:
            return
        with Image.open(self.cover.path) as img:
            if img.width <= max_size[0] and img.height <= max_size[1]:
                return
            img.thumbnail(max_size)
            img.save(self.cover.path, quality=85, optimize=True)

    def get_absolute_url(self):
        return reverse("catalog:book_detail", args=[self.slug])


@receiver(m2m_changed, sender=Book.authors.through)
def authors_changed(sender, instance, action, **kwargs):
    """Authors are saved after the book, so refresh the search text then."""
    if action not in ("post_add", "post_remove", "post_clear"):
        return
    books = [instance] if isinstance(instance, Book) else instance.books.all()
    for book in books:
        Book.objects.filter(pk=book.pk).update(search_text=book.build_search_text())
