import django_filters

from .models import IndiaOrder


class IndiaOrderFilter(django_filters.FilterSet):
    order_status = django_filters.CharFilter(
        field_name="order_status", lookup_expr="iexact"
    )
    payment_type = django_filters.CharFilter(
        field_name="payment_type", lookup_expr="iexact"
    )
    city = django_filters.CharFilter(field_name="city", lookup_expr="icontains")
    state = django_filters.CharFilter(field_name="state", lookup_expr="icontains")
    pin_code = django_filters.CharFilter(field_name="pin_code", lookup_expr="exact")
    date_gte = django_filters.DateFilter(field_name="created_at", lookup_expr="gte")
    date_lte = django_filters.DateFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = IndiaOrder
        fields = [
            "order_status",
            "payment_type",
            "city",
            "state",
            "pin_code",
            "date_gte",
            "date_lte",
        ]
