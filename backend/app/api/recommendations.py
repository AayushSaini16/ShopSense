from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from sqlalchemy.orm import Session

from app.db.database import get_db

from app.schemas.recommendation import (
    SimilarProductsResponse,
)

from app.services.recommendation_service import (
    RecommendationService,
)


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


@router.get(
    "/similar/{product_id}",
    response_model=SimilarProductsResponse,
    summary="Get similar products using TF-IDF",
)
def get_similar_products(

    product_id: int = Path(
        ...,
        gt=0,
        le=9223372036854775807,
        description="Selected product ID",
    ),

    limit: int = Query(
        default=4,
        ge=1,
        le=20,
        description="Number of recommendations",
    ),

    db: Session = Depends(get_db),

):

    service = RecommendationService(db)

    result = service.get_similar_products(
        product_id=product_id,
        limit=limit,
    )

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return result