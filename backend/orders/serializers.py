from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    """Read serializer for order line items."""

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "unit_price", "quantity", "line_total")
        read_only_fields = fields


class OrderSerializer(serializers.ModelSerializer):
    """Read serializer for Order including nested line items."""

    items = OrderItemSerializer(many=True, read_only=True)
    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True, default=None
    )

    class Meta:
        model = Order
        fields = (
            "id",
            "invoice_number",
            "customer_name",
            "customer_email",
            "created_by",
            "created_by_username",
            "total_amount",
            "status",
            "created_at",
            "items",
        )
        read_only_fields = fields


class OrderItemInputSerializer(serializers.Serializer):
    """Input serializer for a single item when creating an order."""

    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    """Input serializer for creating an order with stock deduction."""

    customer_name = serializers.CharField(max_length=200)
    customer_email = serializers.EmailField(required=False, allow_blank=True, default="")
    items = OrderItemInputSerializer(many=True, min_length=1)
