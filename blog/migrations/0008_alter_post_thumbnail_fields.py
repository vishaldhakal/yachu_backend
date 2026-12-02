from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("blog", "0007_post_meta_description_post_meta_title"),
    ]

    operations = [
        migrations.AlterField(
            model_name="post",
            name="thumbnail_image",
            field=models.FileField(blank=True, null=True, upload_to=""),
        ),
        migrations.AlterField(
            model_name="post",
            name="thumbnail_image_alt_description",
            field=models.CharField(blank=True, max_length=300, null=True),
        ),
    ]
