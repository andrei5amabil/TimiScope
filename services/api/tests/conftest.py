from collections.abc import Generator

from fastapi.testclient import TestClient
import pytest
from sqlalchemy.orm import Session

from app.db.session import engine, get_db
from app.main import app
from app.routers.deps import _LOGIN_ATTEMPTS


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    _LOGIN_ATTEMPTS.clear()
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    def override_get_db() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    session.close()
    transaction.rollback()
    connection.close()
