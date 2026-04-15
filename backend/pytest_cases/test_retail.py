import pytest

def test_public_retail_catalog_success(client):
    """Ensure anyone can access the retail catalog without a token and check grouping"""
    response = client.get("/api/retail/catalog")
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    
    # Verify the response is a dictionary (grouped by categories)
    assert type(data) is dict
    
    # Since we added mock data in init_db.py, we know 'Signature Sweets' should exist
    if "Signature Sweets" in data:
        assert type(data["Signature Sweets"]) is list
        
        # Verify the structure of the first item
        first_item = data["Signature Sweets"][0]
        expected_keys = ["id", "sku_code", "item_name", "description", "price", "unit_measure", "image_base64"]
        for key in expected_keys:
            assert key in first_item