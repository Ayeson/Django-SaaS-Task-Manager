import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_landing(client):
    r = client.get("/")
    assert r.status_code == 200

@pytest.mark.django_db
def test_pricing(client):
    r = client.get(reverse("billing:pricing"))
    assert r.status_code == 200

@pytest.mark.django_db
def test_healthz(client):
    r = client.get("/healthz/")
    assert r.status_code == 200
