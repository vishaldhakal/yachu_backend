# Generated manually

import django.db.models.deletion
from django.db import migrations, models


def backfill_project_inventory_used_price(apps, schema_editor):
    ProjectInventoryUsed = apps.get_model("baliyo", "ProjectInventoryUsed")
    ComponentPurchaseItem = apps.get_model("baliyo", "ComponentPurchaseItem")

    items_by_model = {}
    project_items_by_key = {}

    for item in (
        ComponentPurchaseItem.objects.select_related("purchase")
        .only(
            "id",
            "component_model_id",
            "price_per_item",
            "created_at",
            "purchase__purchase_date",
            "purchase__project_id",
        )
    ):
        eff_date = (
            item.purchase.purchase_date
            if item.purchase_id and item.purchase.purchase_date
            else item.created_at.date()
        )
        items_by_model.setdefault(item.component_model_id, []).append(
            (eff_date, item.created_at, item.id, item.price_per_item)
        )

        if item.purchase_id and item.purchase.project_id:
            created_date = item.created_at.date()
            key = (item.purchase.project_id, item.component_model_id, created_date)
            project_items_by_key[key] = (item.id, item.price_per_item)

    for model_id in items_by_model:
        items_by_model[model_id].sort(key=lambda x: (x[0], x[1], x[2]))

    to_update = []
    for used in ProjectInventoryUsed.objects.select_related("inventory").filter(
        price_per_item__isnull=True
    ):
        component_model_id = (
            used.inventory.component_model_id if used.inventory_id else None
        )
        if not component_model_id:
            continue

        used_date = used.created_at.date()

        # 1. If there is a component purchase for this project & component on the same day,
        #    use that purchase item's price.
        proj_match = project_items_by_key.get(
            (used.project_id, component_model_id, used_date)
        )
        if proj_match is not None:
            used.purchase_item_id = proj_match[0]
            used.price_per_item = proj_match[1]
            to_update.append(used)
            continue

        # 2. Otherwise (inventory used directly, not from a component purchase),
        #    use the latest purchase price on or before used.created_at.date().
        model_items = items_by_model.get(component_model_id)
        if not model_items:
            continue

        matched_price = None
        for eff_date, _, _, price in model_items:
            if eff_date <= used_date:
                matched_price = price
            else:
                break

        if matched_price is None:
            matched_price = model_items[0][3]

        used.price_per_item = matched_price
        to_update.append(used)

    if to_update:
        ProjectInventoryUsed.objects.bulk_update(
            to_update, ["price_per_item", "purchase_item"]
        )


class Migration(migrations.Migration):

    dependencies = [
        ("baliyo", "0041_set_including_vat_from_vat_amount"),
    ]

    operations = [
        migrations.AddField(
            model_name="projectinventoryused",
            name="price_per_item",
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="projectinventoryused",
            name="purchase_item",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="project_inventories_used",
                to="baliyo.componentpurchaseitem",
            ),
        ),
        migrations.RunPython(
            backfill_project_inventory_used_price,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
