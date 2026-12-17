from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [("catalog", "0004_copy_authors")]

    operations = [
        # a default lets the old column come back if this is ever undone
        migrations.AlterField(model_name="book", name="author",
                              field=models.CharField(max_length=150, default="")),
        migrations.RemoveField(model_name="book", name="author"),
    ]
