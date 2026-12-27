from django.db import models

# Create your models here.


class IndiaOrder(models.Model):
    ORDER_STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Processing", "Processing"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    ]
    PAYMENT_TYPE = [
        ("UPI", "UPI"),
        ("COD", "COD"),
    ]

    full_name = models.CharField(max_length=100)
    mobile_number = models.CharField(max_length=100)
    email = models.EmailField(null=True, blank=True)
    pin_code = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    landmark = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    payment_type = models.CharField(
        max_length=10,
        choices=PAYMENT_TYPE,
        default="COD",
    )
    total_amount = models.FloatField()
    order_status = models.CharField(
        max_length=100,
        choices=ORDER_STATUS_CHOICES,
        default="Pending",
    )
    order_item = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "India Order"
        verbose_name_plural = "India Orders"

    def __str__(self):
        return self.full_name
