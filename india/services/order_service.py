from ..models import IndiaOrder


def india_order_create(*, data: dict) -> IndiaOrder:
    return IndiaOrder.objects.create(**data)
