from django.db.models import F, Sum
from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from inventory.models import Product
from inventory.serializers import ProductSerializer

from .models import Order
from .pdf import generate_invoice_pdf
from .serializers import OrderCreateSerializer, OrderSerializer
from .services import create_order_with_stock_deduction


class OrderViewSet(viewsets.ModelViewSet):
    """Manage customer orders and downloadable PDF invoices."""

    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return Order.objects.prefetch_related("items").select_related("created_by").all()

    def get_serializer_class(self):
        if self.action == "create":
            return OrderCreateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = create_order_with_stock_deduction(
            user=request.user,
            customer_name=serializer.validated_data["customer_name"],
            customer_email=serializer.validated_data.get("customer_email", ""),
            items_data=serializer.validated_data["items"],
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="invoice")
    def invoice(self, request, pk=None):
        """Generate and return the order's PDF invoice as a downloadable file."""
        order = self.get_object()
        pdf_bytes = generate_invoice_pdf(order)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            f'attachment; filename="invoice_{order.invoice_number}.pdf"'
        )
        return response


class DashboardStatsView(APIView):
    """Aggregated KPIs, low-stock alerts, and recent orders for the dashboard."""

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        active_products = Product.objects.filter(is_active=True)
        low_stock_products = active_products.filter(
            stock_quantity__lte=F("low_stock_threshold")
        )
        total_revenue = (
            Order.objects.filter(status=Order.Status.PAID).aggregate(
                total=Sum("total_amount")
            )["total"]
            or 0
        )
        recent_orders = Order.objects.prefetch_related("items").select_related("created_by")[:5]

        return Response(
            {
                "total_products": active_products.count(),
                "low_stock_count": low_stock_products.count(),
                "total_orders": Order.objects.count(),
                "total_revenue": str(total_revenue),
                "low_stock_products": ProductSerializer(low_stock_products, many=True).data,
                "recent_orders": OrderSerializer(recent_orders, many=True).data,
            }
        )
