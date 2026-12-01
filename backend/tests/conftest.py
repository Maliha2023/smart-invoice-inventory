import pytest
from rest_framework.test import APIClient

from accounts.models import User
from inventory.models import Product


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        username="admin_user",
        email="admin@example.com",
        password="Password123!",
        role=User.Role.ADMIN,
    )


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="staff_user",
        email="staff@example.com",
        password="Password123!",
        role=User.Role.STAFF,
    )


@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def staff_client(staff_user):
    client = APIClient()
    client.force_authenticate(user=staff_user)
    return client


@pytest.fixture
def sample_product(db):
    return Product.objects.create(
        sku="SKU-001",
        name="Wireless Keyboard",
        description="Mechanical wireless keyboard",
        category="Electronics",
        price="79.99",
        stock_quantity=25,
        low_stock_threshold=10,
    )


@pytest.fixture
def low_stock_product(db):
    return Product.objects.create(
        sku="SKU-002",
        name="USB-C Hub",
        description="7-in-1 USB-C adapter",
        category="Accessories",
        price="34.50",
        stock_quantity=4,
        low_stock_threshold=10,
    )
