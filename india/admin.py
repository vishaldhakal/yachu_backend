from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import IndiaOrder


@admin.register(IndiaOrder)
class IndiaOrderAdmin(ModelAdmin):
    list_display = [
        "full_name",
        "mobile_number",
        "city",
        "state",
        "pin_code",
        "payment_type",
        "order_status",
        "total_amount",
        "created_at",
    ]
    list_filter = ["order_status", "payment_type", "state", "created_at"]
    search_fields = ["full_name", "mobile_number", "email", "pin_code", "city"]
