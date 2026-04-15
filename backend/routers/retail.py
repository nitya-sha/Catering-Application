from fastapi import APIRouter, HTTPException, status
from services.retail_service import get_public_retail_catalog

router = APIRouter(prefix="/api/retail", tags=["Retail Storefront"])

@router.get("/catalog")
def fetch_public_catalog():
    """
    API Endpoint to fetch the Sweets and Savouries catalog.
    Items are grouped by category. Unauthenticated public access allowed.
    """
    result = get_public_retail_catalog()
    
    if result["status"] == "error":
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["message"]
        )
        
    return result["data"]