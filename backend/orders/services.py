from collections import defaultdict
from decimal import Decimal
from django.db import transaction
from rest_framework.exceptions import ValidationError

from inventory.models import Product

from .models import Order, OrderItem


@transaction.atomic
def create_order_with_stock_deduction(
    *,
    user,
    customer_name: str,
    customer_email: str,
    items_data: list[dict],
) -> Order:
    """Create an Order, validate stock, and atomically deduct product quantities."""
    if not items_data:
        raise ValidationError({"items": "Order must contain at least one item."})

    # Aggregate quantities per product_id in case the same product appears multiple times
    aggregated: dict[int, int] = defaultdict(int)
    for item in items_data:
        product_id = item["product_id"]
        quantity = item["quantity"]
        if quantity <= 0:
            raise ValidationError({"items": "Item quantity must be greater than zero."})
        aggregated[product_id] += quantity

    # Lock product rows in deterministic order to prevent deadlocks
    product_ids = sorted(aggregated.keys())
    products_qs = Product.objects.select_for_update().filter(id__in=product_ids)
    products_by_id = {p.id: p for p in products_qs}

    missing_ids = [pid for pid in product_ids if pid not in products_by_id]
    if missing_ids:
        raise ValidationError({"items": f"Product(s) not found: {missing_ids}"})

    order = Order.objects.create(
        customer_name=customer_name,
        customer_email=customer_email or "",
        created_by=user,
        status=Order.Status.PAID,
        total_amount=Decimal("0.00"),
    )

    total_amount = Decimal("0.00")
    order_items: list[OrderItem] = []

    for pid in product_ids:
        product = products_by_id[pid]
        qty = aggregated[pid]

        if not product.is_active:
            raise ValidationError(
                {"items": f"Product '{product.name}' is inactive and cannot be ordered."}
            )
        if product.stock_quantity < qty:
            raise ValidationError(
                {
                    "items": (
                        f"Insufficient stock for '{product.name}': "
                        f"requested {qty}, available {product.stock_quantity}."
                    )
                }
            )

        product.stock_quantity -= qty
        product.save(update_fields=["stock_quantity", "updated_at"])

        line_total = (product.price * qty).quantize(Decimal("0.01"))
        total_amount += line_total
        order_items.append(
            OrderItem(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=product.price,
                quantity=qty,
                line_total=line_total,
            )
        )

    OrderItem.objects.bulk_create(order_items)
    order.total_amount = total_amount.quantize(Decimal("0.01"))
    order.save(update_fields=["total_amount"])
    return order
