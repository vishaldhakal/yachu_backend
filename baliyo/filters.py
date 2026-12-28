import django_filters

from .models import (
    Component,
    ComponentModel,
    ComponentPurchase,
    Expense,
    Inventory,
    ProjectDailyUpdate,
    ProjectIncome,
    ProjectInventoryUsed,
    ProjectTool,
    Vendor,
)


class VendorFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    phone_no = django_filters.CharFilter(field_name="phone_no", lookup_expr="icontains")

    class Meta:
        model = Vendor
        fields = ["name", "phone_no"]


class ProjectToolFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = ProjectTool
        fields = ["name"]


class ComponentFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    vendor = django_filters.NumberFilter(field_name="vendor__id", lookup_expr="exact")
    vendor_name = django_filters.CharFilter(
        field_name="vendor__name", lookup_expr="icontains"
    )

    class Meta:
        model = Component
        fields = ["name", "vendor", "vendor_name"]


class ComponentModelFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    component = django_filters.NumberFilter(
        field_name="component__id", lookup_expr="exact"
    )
    component_name = django_filters.CharFilter(
        field_name="component__name", lookup_expr="icontains"
    )

    class Meta:
        model = ComponentModel
        fields = ["name", "component", "component_name"]


class InventoryFilter(django_filters.FilterSet):
    component_model = django_filters.NumberFilter(
        field_name="component_model__id", lookup_expr="exact"
    )
    component_model_name = django_filters.CharFilter(
        field_name="component_model__name", lookup_expr="icontains"
    )
    component = django_filters.NumberFilter(
        field_name="component_model__component__id", lookup_expr="exact"
    )
    component_name = django_filters.CharFilter(
        field_name="component_model__component__name", lookup_expr="icontains"
    )
    vendor = django_filters.NumberFilter(
        field_name="component_model__component__vendor__id", lookup_expr="exact"
    )
    vendor_name = django_filters.CharFilter(
        field_name="component_model__component__vendor__name", lookup_expr="icontains"
    )
    min_quantity = django_filters.NumberFilter(field_name="quantity", lookup_expr="gte")
    max_quantity = django_filters.NumberFilter(field_name="quantity", lookup_expr="lte")

    class Meta:
        model = Inventory
        fields = [
            "component_model",
            "component_model_name",
            "component",
            "component_name",
            "vendor",
            "vendor_name",
            "min_quantity",
            "max_quantity",
        ]


class ComponentPurchaseFilter(django_filters.FilterSet):
    vendor = django_filters.NumberFilter(field_name="vendor__id", lookup_expr="exact")
    vendor_name = django_filters.CharFilter(
        field_name="vendor__name", lookup_expr="icontains"
    )
    project = django_filters.NumberFilter(field_name="project__id", lookup_expr="exact")
    project_title = django_filters.CharFilter(
        field_name="project__title", lookup_expr="icontains"
    )
    purchase_date = django_filters.DateFilter(field_name="purchase_date")
    min_price = django_filters.NumberFilter(field_name="total_price", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="total_price", lookup_expr="lte")

    class Meta:
        model = ComponentPurchase
        fields = [
            "vendor",
            "vendor_name",
            "project",
            "project_title",
            "purchase_date",
            "min_price",
            "max_price",
        ]


class ProjectInventoryUsedFilter(django_filters.FilterSet):
    project = django_filters.NumberFilter(field_name="project__id", lookup_expr="exact")
    inventory = django_filters.NumberFilter(
        field_name="inventory__id", lookup_expr="exact"
    )
    component_model_name = django_filters.CharFilter(
        field_name="inventory__component_model__name", lookup_expr="icontains"
    )
    component_name = django_filters.CharFilter(
        field_name="inventory__component_model__component__name",
        lookup_expr="icontains",
    )

    class Meta:
        model = ProjectInventoryUsed
        fields = ["project", "inventory", "component_model_name", "component_name"]


class ProjectDailyUpdateFilter(django_filters.FilterSet):
    project = django_filters.NumberFilter(field_name="project__id", lookup_expr="exact")
    category = django_filters.CharFilter(
        field_name="project__category__slug", lookup_expr="exact"
    )
    date = django_filters.DateFilter(field_name="date", lookup_expr="exact")
    date_gte = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_lte = django_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = ProjectDailyUpdate
        fields = ["project", "category", "date", "date_gte", "date_lte"]


class ExpenseFilter(django_filters.FilterSet):
    project = django_filters.NumberFilter(field_name="project__id", lookup_expr="exact")
    date = django_filters.DateFilter(field_name="date", lookup_expr="exact")
    date_gte = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_lte = django_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = Expense
        fields = ["project", "date", "date_gte", "date_lte"]


class ProjectIncomeFilter(django_filters.FilterSet):
    project = django_filters.NumberFilter(field_name="project__id", lookup_expr="exact")
    payment_method = django_filters.CharFilter(
        field_name="payment_method", lookup_expr="iexact"
    )
    date = django_filters.DateFilter(field_name="date", lookup_expr="exact")
    date_gte = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_lte = django_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = ProjectIncome
        fields = ["project", "payment_method", "date", "date_gte", "date_lte"]
