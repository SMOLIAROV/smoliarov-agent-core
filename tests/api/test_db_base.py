from api.db import base


def test_get_db_closes_session_after_generator_finishes(monkeypatch):
    closed = False

    class FakeSession:
        def close(self):
            nonlocal closed
            closed = True

    db_session = FakeSession()
    monkeypatch.setattr(base, "SessionFactory", lambda: db_session)

    db_generator = base.get_db()
    assert next(db_generator) is db_session
    assert not closed

    db_generator.close()

    assert closed
