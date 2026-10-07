from pathlib import Path

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

env_path = Path(__file__).parent.parent / ".env.test"
load_dotenv(env_path, override=True)

from api.core.config import settings  # noqa: E402
from api.db.base import Base  # noqa: E402


@pytest.fixture(scope="session")
def engine():
    engine = create_engine(settings.DB.URL)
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
