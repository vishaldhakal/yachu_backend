from rest_framework import serializers

from .models import IndiaOrder


class IndiaOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndiaOrder
        fields = [
            "id",
            "full_name",
            "mobile_number",
            "email",
            "pin_code",
            "address",
            "landmark",
            "city",
            "state",
            "payment_type",
            "total_amount",
            "order_item",
            "order_status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_total_amount(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError("Total amount cannot be negative.")
        return value
