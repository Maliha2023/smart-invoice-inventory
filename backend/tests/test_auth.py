import pytest
from django.urls import reverse
from rest_framework import status

from accounts.models import User


@pytest.mark.django_db
def test_register_and_login_jwt(api_client):
    register_url = reverse("auth-register")
    payload = {
        "username": "new_staff",
        "email": "newstaff@example.com",
        "password": "Password123!",
        "role": User.Role.STAFF,
    }
    res = api_client.post(register_url, payload, format="json")
    assert res.status_code == status.HTTP_201_CREATED
    assert "access" in res.data
    assert "refresh" in res.data
    assert res.data["user"]["role"] == User.Role.STAFF

    login_url = reverse("auth-login")
    login_res = api_client.post(
        login_url,
        {"username": "new_staff", "password": "Password123!"},
        format="json",
    )
    assert login_res.status_code == status.HTTP_200_OK
    assert "access" in login_res.data
    assert login_res.data["user"]["username"] == "new_staff"

    me_url = reverse("auth-me")
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
    me_res = api_client.get(me_url)
    assert me_res.status_code == status.HTTP_200_OK
    assert me_res.data["username"] == "new_staff"


@pytest.mark.django_db
def test_unauthenticated_access_rejected(api_client):
    res = api_client.get(reverse("auth-me"))
    assert res.status_code == status.HTTP_401_UNAUTHORIZED


def test_health_endpoints(api_client):
    root_res = api_client.get("/")
    api_res = api_client.get("/api/health/")
    assert root_res.status_code == status.HTTP_200_OK
    assert root_res.json()["status"] == "ok"
    assert api_res.status_code == status.HTTP_200_OK
    assert api_res.json()["status"] == "ok"
