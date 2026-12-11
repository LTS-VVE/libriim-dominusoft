from django.db import migrations


def copy_authors(apps, schema_editor):
    """Turn the old text field "Name1, Name2" into Author rows."""
    Book = apps.get_model("catalog", "Book")
    Author = apps.get_model("catalog", "Author")
    for book in Book.objects.all():
        for name in book.author.split(","):
            name = name.strip()[:150]
            if name:
                book.authors.add(Author.objects.get_or_create(name=name)[0])


def copy_authors_back(apps, schema_editor):
    Book = apps.get_model("catalog", "Book")
    for book in Book.objects.all():
        book.author = ", ".join(a.name for a in book.authors.all())[:150]
        book.save(update_fields=["author"])


class Migration(migrations.Migration):

    dependencies = [("catalog", "0003_authors_publishers_language")]

    operations = [migrations.RunPython(copy_authors, copy_authors_back)]
