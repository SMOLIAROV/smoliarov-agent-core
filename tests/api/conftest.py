import pytest
from fastapi.testclient import TestClient

from api.db.base import get_db
from api.main import app


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    async def app_with_real_client(scope, receive, send):
        if scope["type"] == "http":
            scope["client"] = ("127.0.0.1", 12345)
        await app(scope, receive, send)

    yield TestClient(app_with_real_client)
    app.dependency_overrides.clear()
