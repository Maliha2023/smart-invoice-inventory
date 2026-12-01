import pytest
from decimal import Decimal
from rest_framework import status


@pytest.mark.django_db
def test_create_order_deducts_stock_and_generates_pdf(staff_client, sample_product):
    initial_stock = sample_product.stock_quantity
    payload = {
        "customer_name": "Acme Corp",
        "customer_email": "billing@acme.com",
        "items": [{"product_id": sample_product.id, "quantity": 3}],
    }
    res = staff_client.post("/api/orders/", payload, format="json")
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["invoice_number"].startswith("INV-")
    assert Decimal(res.data["total_amount"]) == Decimal("239.97")
    assert len(res.data["items"]) == 1

    sample_product.refresh_from_db()
    assert sample_product.stock_quantity == initial_stock - 3

    order_id = res.data["id"]
    pdf_res = staff_client.get(f"/api/orders/{order_id}/invoice/")
    assert pdf_res.status_code == status.HTTP_200_OK
    assert pdf_res["Content-Type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF")


@pytest.mark.django_db
def test_order_fails_atomically_on_insufficient_stock(
    staff_client, sample_product, low_stock_product
):
    payload = {
        "customer_name": "Test Buyer",
        "items": [
            {"product_id": sample_product.id, "quantity": 2},
            {"product_id": low_stock_product.id, "quantity": 999},
        ],
    }
    res = staff_client.post("/api/orders/", payload, format="json")
    assert res.status_code == status.HTTP_400_BAD_REQUEST

    # Verify atomic rollback: sample_product stock must remain untouched
    sample_product.refresh_from_db()
    low_stock_product.refresh_from_db()
    assert sample_product.stock_quantity == 25
    assert low_stock_product.stock_quantity == 4


@pytest.mark.django_db
def test_dashboard_stats_endpoint(staff_client, sample_product, low_stock_product):
    staff_client.post(
        "/api/orders/",
        {
            "customer_name": "Jane Doe",
            "items": [{"product_id": sample_product.id, "quantity": 1}],
        },
        format="json",
    )
    res = staff_client.get("/api/dashboard/stats/")
    assert res.status_code == status.HTTP_200_OK
    assert res.data["total_products"] == 2
    assert res.data["low_stock_count"] == 1
    assert res.data["total_orders"] == 1
    assert Decimal(res.data["total_revenue"]) == Decimal("79.99")
