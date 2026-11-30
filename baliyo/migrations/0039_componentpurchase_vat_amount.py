# Generated manually for ComponentPurchase.vat_amount

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("baliyo", "0038_expense"),
    ]

    operations = [
        migrations.AddField(
            model_name="componentpurchase",
            name="vat_amount",
            field=models.FloatField(blank=True, null=True),
        ),
    ]
