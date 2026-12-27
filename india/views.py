from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny

from .filters import IndiaOrderFilter
from .selectors import india_order_list_select
from .serializers import IndiaOrderSerializer
from .services import india_order_create


class IndiaOrderPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class IndiaOrderListCreateView(generics.ListCreateAPIView):
    serializer_class = IndiaOrderSerializer
    permission_classes = [AllowAny]
    pagination_class = IndiaOrderPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = IndiaOrderFilter
    search_fields = [
        "full_name",
        "mobile_number",
        "email",
        "pin_code",
        "city",
        "state",
    ]
    ordering_fields = ["created_at", "total_amount"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return india_order_list_select()

    def perform_create(self, serializer):
        serializer.instance = india_order_create(data=serializer.validated_data)


class IndiaOrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = IndiaOrderSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return india_order_list_select()
