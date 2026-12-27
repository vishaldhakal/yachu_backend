from django.contrib import admin

from .models import IndiaOrder


@admin.register(IndiaOrder)
class IndiaOrderAdmin(admin.ModelAdmin):
    list_display = [
        "full_name",
        "mobile_number",
        "city",
        "state",
        "pin_code",
        "payment_type",
        "total_amount",
        "created_at",
    ]
    list_filter = ["payment_type", "state", "created_at"]
    search_fields = ["full_name", "mobile_number", "email", "pin_code", "city"]
