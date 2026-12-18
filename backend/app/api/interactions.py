from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from app.api.dependencies import CurrentUser

from app.db.database import get_db

from app.repositories.interaction_repository import (
    InteractionRepository,
)

from app.schemas.interaction import (
    InteractionCreate,
    InteractionResponse,
)


router = APIRouter(
    prefix="/interactions",
    tags=["Interactions"],
)


@router.post(
    "",
    response_model=InteractionResponse,
    status_code=status.HTTP_200_OK,
    summary="Record a customer interaction",
)
def record_interaction(
    interaction: InteractionCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):

    repository = InteractionRepository(db)

    result = repository.record_interaction(
        user_id=current_user.id,
        product_id=interaction.product_id,
        interaction_type=interaction.interaction_type,
    )

    if result is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return result