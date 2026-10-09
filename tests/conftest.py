from pathlib import Path

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

env_path = Path(__file__).parent.parent / ".env.test"
load_dotenv(env_path, override=True)

from api.core.config import settings  # noqa: E402
from api.db.base import Base, get_db  # noqa: E402
from api.main import app  # noqa: E402


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    async def app_with_real_client(scope, receive, send):
        if scope["type"] == "http":
            scope["client"] = ("127.0.0.1", 12345)
        await app(scope, receive, send)

    yield TestClient(app_with_real_client, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(settings.DB.url)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(engine):
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()

    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def _restart_savepoint(session, trans):
        if trans.nested and not trans._parent.nested:
            session.begin_nested()

    yield session

    session.close()
    if transaction.is_active:
        transaction.rollback()
    connection.close()


@pytest.fixture(scope="function", autouse=False)
def clean_auth_tables(engine):
    yield

    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE TABLE verification_codes, sessions, users "
                "RESTART IDENTITY CASCADE"
            )
        )
