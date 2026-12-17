# ShopSense Database Design

## Overview

ShopSense uses a relational database design to support
e-commerce operations and personalized product recommendations.

The planned database implementation uses PostgreSQL,
SQLAlchemy ORM and Alembic migrations.

## Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| CARTS : owns
    CARTS ||--o{ CART_ITEMS : contains
    PRODUCTS ||--o{ CART_ITEMS : appears_in

    USERS ||--o{ WISHLISTS : saves
    PRODUCTS ||--o{ WISHLISTS : saved_in

    CATEGORIES ||--o{ PRODUCTS : contains

    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : purchased_in

    USERS ||--o{ REVIEWS : writes
    PRODUCTS ||--o{ REVIEWS : receives

    USERS ||--o{ USER_INTERACTIONS : performs
    PRODUCTS ||--o{ USER_INTERACTIONS : receives

    USERS ||--o{ ADDRESSES : has
```

Guest interactions may have a null user_id and are associated
with a browsing session.

## Database Tables

| Table | Responsibility |
|---|---|
| users | Customer accounts |
| categories | Product classification |
| products | Product catalogue and inventory |
| carts | Active shopping carts |
| cart_items | Products and quantities in carts |
| wishlists | Saved products |
| orders | Customer orders |
| order_items | Purchased products and historical prices |
| reviews | Ratings and feedback |
| user_interactions | Behavioural recommendation data |
| addresses | Saved delivery addresses |

## Design Decisions

- Normalize product categories to reduce duplication.
- Enforce unique email addresses.
- Use foreign keys for referential integrity.
- Use composite keys to prevent duplicate cart and wishlist entries.
- Preserve purchase-time prices and shipping address snapshots.
- Store hashed passwords.
- Record timestamped interactions for recommendation models.
- Enforce non-negative inventory quantities.
- Restrict product ratings to the valid range.

## Recommendation Data

The recommendation engine will use both explicit
and implicit feedback.

### Explicit Feedback

- Product ratings
- Customer reviews

### Implicit Feedback

- Product views
- Wishlist additions
- Cart additions
- Purchases

## Implementation Status

Database design completed.

SQLAlchemy models and Alembic migrations are planned.