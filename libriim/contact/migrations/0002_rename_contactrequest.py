from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [("contact", "0001_initial")]

    operations = [
        migrations.RenameModel("ContactMessage", "ContactRequest"),
        migrations.AlterModelOptions(
            name="contactrequest",
            options={"ordering": ["-created_at"],
                     "verbose_name": "kërkesë kontakti",
                     "verbose_name_plural": "kërkesat e kontaktit"},
        ),
    ]
