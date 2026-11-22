from collections.abc import Callable, Generator, Sequence

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import seed as seed_module
from app.db.session import engine
from app.models.category import Category
from app.models.user import User


@pytest.fixture()
def seed_db() -> Generator[tuple[Session, Callable[[], Session]], None, None]:
    connection = engine.connect()
    transaction = connection.begin()

    def make_session() -> Session:
        return Session(bind=connection, join_transaction_mode="create_savepoint")

    session = make_session()
    try:
        yield session, make_session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def _snapshot(
    session: Session, names: list[str], emails: list[str]
) -> tuple[Sequence[tuple], Sequence[tuple]]:
    category_columns = list(Category.__table__.columns)
    user_columns = list(User.__table__.columns)
    categories = session.execute(
        select(*category_columns)
        .where(Category.name.in_(names))
        .order_by(Category.name)
    ).all()
    users = session.execute(
        select(*user_columns).where(User.email.in_(emails)).order_by(User.email)
    ).all()
    return categories, users


def test_run_seed_is_idempotent(
    seed_db: tuple[Session, Callable[[], Session]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session, make_session = seed_db
    emails = [user["email"] for user in seed_module._build_seed_users()]
    names = [category["name"] for category in seed_module.SEED_CATEGORIES]

    session.execute(delete(User).where(User.email.in_(emails)))
    session.execute(delete(Category).where(Category.name.in_(names)))
    session.commit()
    monkeypatch.setattr(seed_module, "SessionLocal", make_session)

    seed_module.run_seed()
    first = _snapshot(session, names, emails)

    seed_module.run_seed()
    second = _snapshot(session, names, emails)

    assert second == first
    assert len(first[0]) == len(names)
    assert len(first[1]) == len(emails)
