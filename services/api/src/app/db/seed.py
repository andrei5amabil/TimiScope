from datetime import datetime, timezone
import uuid

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.category import Category
from app.models.user import User

SEED_CATEGORIES = [
    {
        "id": uuid.UUID("cfa48dc2-8070-4840-8e03-48315600957c"),
        "name": "Infrastructure",
        "description": "Roads, sidewalks, streetlights and public infrastructure.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("8a247a58-5102-4456-a10b-0cb8b52901d5"),
        "name": "Mobility & Transport",
        "description": "Traffic, cycling, accessibility and transportation.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("d4734d54-2f6a-4135-bbf0-285411a2a5c1"),
        "name": "Environment",
        "description": "Waste, pollution, flooding and environmental observations.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("6f585124-e07e-4a4b-97f7-c3e57b3d3c28"),
        "name": "Public Spaces",
        "description": "Parks, public facilities and accessibility.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("774a2211-9c93-4295-bd8a-f73fc5d1f528"),
        "name": "Community & Events",
        "description": "Concerts, festivals, markets and community activities.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("5e2f6d99-db3a-4961-9272-0377b5b42850"),
        "name": "Food & Drink",
        "description": "Restaurants, cafes and food-related activities.",
        "is_active": True,
    },
    {
        "id": uuid.UUID("5659060f-64ce-411c-ad23-9b6fc307ad54"),
        "name": "Education & Culture",
        "description": "Educational and cultural activities.",
        "is_active": True,
    },
]

DEV_SEED_PASSWORD = "DevPassword123!"


def _build_seed_users() -> list[dict]:
    now = datetime.now(timezone.utc)
    shared_hash = hash_password(DEV_SEED_PASSWORD)
    return [
        {
            "email": "citizen@timiscope.ro",
            "username": "citizen_dev",
            "password_hash": shared_hash,
            "role": "personal",
            "email_verified_at": now,
            "is_active": True,
        },
        {
            "email": "business@timiscope.ro",
            "username": "business_dev",
            "password_hash": shared_hash,
            "role": "business",
            "email_verified_at": now,
            "is_active": True,
        },
        {
            "email": "admin@timiscope.ro",
            "username": "admin_dev",
            "password_hash": shared_hash,
            "role": "admin",
            "email_verified_at": now,
            "is_active": True,
        },
    ]


def seed_categories(session: Session) -> int:
    stmt = (
        pg_insert(Category)
        .values(SEED_CATEGORIES)
        .on_conflict_do_nothing(index_elements=["name"])
    )
    result = session.execute(stmt)
    return result.rowcount or 0


def seed_users(session: Session) -> int:
    stmt = (
        pg_insert(User)
        .values(_build_seed_users())
        .on_conflict_do_nothing()
    )
    result = session.execute(stmt)
    return result.rowcount or 0


def run_seed() -> None:
    with SessionLocal() as session:
        inserted_categories = seed_categories(session)
        inserted_users = seed_users(session)
        session.commit()
    print(
        f"Seed complete: {inserted_categories} categories inserted, "
        f"{inserted_users} users inserted."
    )


if __name__ == "__main__":
    run_seed()