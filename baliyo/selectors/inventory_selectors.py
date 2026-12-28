from django.db.models import (
    ExpressionWrapper,
    F,
    FloatField,
    OuterRef,
    QuerySet,
    Subquery,
    Sum,
)
from django.db.models.functions import Coalesce

from ..models import (
    BillOfMaterial,
    Component,
    ComponentModel,
    ComponentPurchase,
    ComponentPurchaseItem,
    Expense,
    Inventory,
    Project,
    ProjectDailyUpdate,
    ProjectIncome,
    ProjectInventoryUsed,
    ProjectTool,
    ProjectToolUsed,
    Vendor,
)


def vendor_list_select() -> QuerySet[Vendor]:
    return Vendor.objects.all().order_by("-created_at")


def vendor_detail_select(vendor_id: int) -> Vendor:
    return Vendor.objects.filter(id=vendor_id).first()


def vendor_detail_select_by_slug(slug: str) -> Vendor:
    return Vendor.objects.filter(slug=slug).first()


def bill_of_material_list_select() -> QuerySet[BillOfMaterial]:
    return BillOfMaterial.objects.all().select_related("vendor").order_by("-created_at")


def project_tool_list_select() -> QuerySet[ProjectTool]:
    return ProjectTool.objects.all().order_by("-created_at")


def project_tool_used_list_select() -> QuerySet[ProjectToolUsed]:
    return (
        ProjectToolUsed.objects
        .all()
        .select_related("project", "tool")
        .order_by("-created_at")
    )


def project_tool_detail_select_by_slug(slug: str) -> ProjectTool:
    return ProjectTool.objects.filter(slug=slug).first()


def component_list_select() -> QuerySet[Component]:
    return Component.objects.all().select_related("vendor").order_by("-created_at")


def component_detail_select(component_id: int) -> Component:
    return (
        Component.objects
        .filter(id=component_id)
        .select_related("vendor")
        .prefetch_related("models")
        .first()
    )


def component_detail_select_by_slug(slug: str) -> Component:
    return (
        Component.objects
        .filter(slug=slug)
        .select_related("vendor")
        .prefetch_related("models")
        .first()
    )


def component_model_detail_select_by_slug(slug: str) -> ComponentModel:
    return (
        ComponentModel.objects
        .filter(slug=slug)
        .select_related("component", "component__vendor")
        .first()
    )


def component_model_list_select() -> QuerySet[ComponentModel]:
    return (
        ComponentModel.objects
        .all()
        .select_related("component", "component__vendor")
        .order_by("-created_at")
    )


def component_purchase_list_select() -> QuerySet[ComponentPurchase]:
    return (
        ComponentPurchase.objects
        .all()
        .select_related(
            "vendor",
            "project",
        )
        .prefetch_related(
            "items",
            "items__component_model",
            "items__component_model__component",
            "items__component_model__component__vendor",
        )
        .order_by("-created_at")
    )


def inventory_list_select() -> QuerySet[Inventory]:
    latest_unit_price = Subquery(
        ComponentPurchaseItem.objects
        .filter(component_model=OuterRef("component_model"))
        .order_by("-created_at")
        .values("price_per_item")[:1],
        output_field=FloatField(),
    )

    return (
        Inventory.objects
        .all()
        .select_related(
            "component_model",
            "component_model__component",
            "component_model__component__vendor",
        )
        .annotate(
            _unit_price=Coalesce(latest_unit_price, 0.0, output_field=FloatField())
        )
        .annotate(
            _total_price=ExpressionWrapper(
                F("quantity") * F("_unit_price"),
                output_field=FloatField(),
            )
        )
        .order_by("-created_at")
    )


def project_inventory_used_list_select() -> QuerySet[ProjectInventoryUsed]:
    latest_unit_price = Subquery(
        ComponentPurchaseItem.objects
        .filter(component_model=OuterRef("inventory__component_model"))
        .order_by("-created_at")
        .values("price_per_item")[:1],
        output_field=FloatField(),
    )

    return (
        ProjectInventoryUsed.objects
        .all()
        .select_related(
            "project",
            "inventory",
            "inventory__component_model",
            "inventory__component_model__component",
            "inventory__component_model__component__vendor",
            "purchase_item",
            "purchase_item__purchase",
        )
        .annotate(
            _unit_price=Coalesce(
                F("price_per_item"),
                F("purchase_item__price_per_item"),
                latest_unit_price,
                0.0,
                output_field=FloatField(),
            )
        )
        .annotate(
            _total_price=ExpressionWrapper(
                F("quantity") * F("_unit_price"),
                output_field=FloatField(),
            )
        )
        .order_by("-created_at")
    )


def project_daily_update_list_select() -> QuerySet[ProjectDailyUpdate]:
    return (
        ProjectDailyUpdate.objects
        .all()
        .select_related("project")
        .order_by("-created_at")
    )


def expense_list_select() -> QuerySet[Expense]:
    return Expense.objects.all().select_related("project").order_by("-created_at")


def project_income_list_select() -> QuerySet[ProjectIncome]:
    return ProjectIncome.objects.all().select_related("project").order_by("-created_at")


def project_cost_summary(*, project: Project) -> dict:
    latest_unit_price = Subquery(
        ComponentPurchaseItem.objects
        .filter(component_model=OuterRef("inventory__component_model"))
        .order_by("-created_at")
        .values("price_per_item")[:1],
        output_field=FloatField(),
    )

    inventory_used_subtotal = (
        ProjectInventoryUsed.objects
        .filter(project=project)
        .annotate(
            _unit_price=Coalesce(
                F("price_per_item"),
                F("purchase_item__price_per_item"),
                latest_unit_price,
                0.0,
                output_field=FloatField(),
            )
        )
        .annotate(
            _line_total=ExpressionWrapper(
                F("quantity") * F("_unit_price"),
                output_field=FloatField(),
            )
        )
        .aggregate(total=Coalesce(Sum("_line_total"), 0.0, output_field=FloatField()))
    )["total"]

    expense_total = Expense.objects.filter(project=project).aggregate(
        total=Coalesce(Sum("price"), 0.0, output_field=FloatField())
    )["total"]

    income_total = ProjectIncome.objects.filter(project=project).aggregate(
        total=Coalesce(Sum("amount"), 0.0, output_field=FloatField())
    )["total"]

    inventory_used_subtotal = round(float(inventory_used_subtotal or 0.0), 2)
    inventory_used_vat = round(inventory_used_subtotal * 0.13, 2)
    total_inventory_used = round(inventory_used_subtotal + inventory_used_vat, 2)
    expense_total = round(float(expense_total or 0.0), 2)
    grand_total = round(total_inventory_used + expense_total, 2)
    income_total = round(float(income_total or 0.0), 2)
    profit_loss = round(income_total - grand_total, 2)

    if profit_loss > 0:
        profit_loss_status = "profit"
    elif profit_loss < 0:
        profit_loss_status = "loss"
    else:
        profit_loss_status = "break_even"

    return {
        "project_id": project.id,
        "project_title": project.title,
        "project_slug": project.slug,
        "inventory_used_subtotal": inventory_used_subtotal,
        "inventory_used_vat": inventory_used_vat,
        "total_inventory_used": total_inventory_used,
        "total_expense": expense_total,
        "grand_total": grand_total,
        "total_income": income_total,
        "profit_loss": profit_loss,
        "profit_loss_status": profit_loss_status,
    }
