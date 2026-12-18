from sqlalchemy import (
    case,
    func,
    select,
)

from sqlalchemy.dialects.postgresql import insert

from sqlalchemy.orm import Session

from app.models.product import Product

from app.models.user_interaction import (
    UserInteraction,
)


class InteractionRepository:

    def __init__(self, db: Session):

        self.db = db

    def record_interaction(
        self,
        user_id: int,
        product_id: int,
        interaction_type: str,
    ) -> UserInteraction | None:

        # Verify that the product is active

        product_statement = (
            select(Product.id)
            .where(
                Product.id == product_id,
                Product.is_active.is_(True),
            )
            .with_for_update(read=True)
        )

        existing_product = self.db.scalar(
            product_statement
        )

        if existing_product is None:

            return None

        # PostgreSQL UPSERT

        statement = (
            insert(UserInteraction)
            .values(
                user_id=user_id,
                product_id=product_id,
                interaction_type=interaction_type,
            )
            .on_conflict_do_update(
                constraint="uq_user_product_interaction",
                set_={
                    "created_at": func.now(),
                },
            )
            .returning(UserInteraction)
        )

        interaction = self.db.scalars(
            statement,
            execution_options={
                "populate_existing": True,
            },
        ).one()

        self.db.commit()

        return interaction

    def get_user_preferences(
        self,
        user_id: int,
        limit: int = 50,
    ):

        # Assign importance to customer actions

        interaction_weight = case(
            (
                UserInteraction.interaction_type
                == "cart",
                5,
            ),
            (
                UserInteraction.interaction_type
                == "wishlist",
                3,
            ),
            (
                UserInteraction.interaction_type
                == "view",
                1,
            ),
            else_=0,
        )

        # Use the strongest interaction per product

        statement = (
            select(
                UserInteraction.product_id,

                func.max(
                    interaction_weight
                ).label("weight"),

                func.max(
                    UserInteraction.created_at
                ).label("last_interaction"),
            )
            .join(
                Product,
                Product.id
                == UserInteraction.product_id,
            )
            .where(
                UserInteraction.user_id == user_id,

                Product.is_active.is_(True),
            )
            .group_by(
                UserInteraction.product_id
            )
            .order_by(
                func.max(
                    UserInteraction.created_at
                ).desc(),

                UserInteraction.product_id.asc(),
            )
            .limit(limit)
        )

        return self.db.execute(
            statement
        ).all()