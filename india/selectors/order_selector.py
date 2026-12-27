from django.db.models import QuerySet

from ..models import IndiaOrder


def india_order_list_select() -> QuerySet[IndiaOrder]:
    return IndiaOrder.objects.all().order_by("-created_at")
