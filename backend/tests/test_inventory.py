import pytest
from rest_framework import status


@pytest.mark.django_db
def test_admin_can_create_and_update_product(admin_client):
    payload = {
        "sku": "SKU-100",
        "name": "Ergonomic Mouse",
        "category": "Electronics",
        "price": "49.99",
        "stock_quantity": 30,
        "low_stock_threshold": 5,
    }
    res = admin_client.post("/api/products/", payload, format="json")
    assert res.status_code == status.HTTP_201_CREATED
    assert res.data["is_low_stock"] is False

    product_id = res.data["id"]
    patch_res = admin_client.patch(
        f"/api/products/{product_id}/",
        {"stock_quantity": 3},
        format="json",
    )
    assert patch_res.status_code == status.HTTP_200_OK
    assert patch_res.data["is_low_stock"] is True


@pytest.mark.django_db
def test_staff_can_read_but_cannot_mutate_products(staff_client, sample_product):
    list_res = staff_client.get("/api/products/")
    assert list_res.status_code == status.HTTP_200_OK
    assert len(list_res.data) == 1

    create_res = staff_client.post(
        "/api/products/",
        {"sku": "SKU-999", "name": "Blocked", "price": "10.00", "stock_quantity": 5},
        format="json",
    )
    assert create_res.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_low_stock_alert_endpoint(staff_client, sample_product, low_stock_product):
    res = staff_client.get("/api/products/low-stock/")
    assert res.status_code == status.HTTP_200_OK
    skus = [item["sku"] for item in res.data]
    assert low_stock_product.sku in skus
    assert sample_product.sku not in skus
