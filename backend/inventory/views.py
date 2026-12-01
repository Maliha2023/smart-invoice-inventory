from django.db.models import F, Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.permissions import IsAdminOrReadOnly, IsAdminRole

from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """CRUD and low-stock filtering for inventory products."""

    serializer_class = ProductSerializer
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self):
        queryset = Product.objects.all()
        search = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        low_stock = self.request.query_params.get("low_stock")
        active_only = self.request.query_params.get("active_only")

        if active_only == "true":
            queryset = queryset.filter(is_active=True)
        if category:
            queryset = queryset.filter(category__iexact=category)
        if low_stock == "true":
            queryset = queryset.filter(
                is_active=True,
                stock_quantity__lte=F("low_stock_threshold"),
            )
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(sku__icontains=search)
                | Q(category__icontains=search)
            )
        return queryset

    @action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        """Return all active products at or below their low-stock threshold."""
        products = Product.objects.filter(
            is_active=True,
            stock_quantity__lte=F("low_stock_threshold"),
        )
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAdminRole],
        url_path="restock",
    )
    def restock(self, request, pk=None):
        """Increment product stock by a positive integer quantity (Admin only)."""
        product = self.get_object()
        try:
            quantity = int(request.data.get("quantity", 0))
        except (TypeError, ValueError):
            return Response(
                {"detail": "Quantity must be a positive integer."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if quantity <= 0:
            return Response(
                {"detail": "Quantity must be greater than zero."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        product.stock_quantity += quantity
        product.save(update_fields=["stock_quantity", "updated_at"])
        return Response(self.get_serializer(product).data)
