# Generated manually

from django.db import migrations


def set_including_vat_from_vat_amount(apps, schema_editor):
    ComponentPurchase = apps.get_model("baliyo", "ComponentPurchase")
    ComponentPurchase.objects.filter(
        vat_amount__isnull=False,
        vat_amount__gt=0,
    ).update(including_vat=True)


class Migration(migrations.Migration):

    dependencies = [
        ("baliyo", "0040_componentpurchase_including_vat"),
    ]

    operations = [
        migrations.RunPython(
            set_including_vat_from_vat_amount,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
