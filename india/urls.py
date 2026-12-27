from django.urls import path

from .views import IndiaOrderDetailView, IndiaOrderListCreateView

urlpatterns = [
    path(
        "india-orders/",
        IndiaOrderListCreateView.as_view(),
        name="india-order-list-create",
    ),
    path(
        "india-orders/<int:pk>/",
        IndiaOrderDetailView.as_view(),
        name="india-order-detail",
    ),
]
