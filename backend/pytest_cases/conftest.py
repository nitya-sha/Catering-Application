import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app
from security import create_access_token
import pytest
from fastapi.testclient import TestClient



@pytest.fixture(scope="module")
def client():
    """Provides the FastAPI TestClient"""
    return TestClient(app)

@pytest.fixture(scope="module")
def visitor_token():
    """Generates a mock Visitor token for customer tests"""
    token_data = {"phone_number": "9998887777", "role": "Visitor"}
    return create_access_token(token_data)

@pytest.fixture(scope="module")
def admin_token():
    """Generates a mock Admin token for admin tests"""
    token_data = {"phone_number": "0000000000", "role": "Admin"}
    return create_access_token(token_data)

@pytest.fixture(scope="module")
def visitor_headers(visitor_token):
    return {"Authorization": f"Bearer {visitor_token}"}

@pytest.fixture(scope="module")
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}