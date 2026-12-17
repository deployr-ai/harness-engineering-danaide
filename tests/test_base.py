import app.db


def test_postgres_responde():
    assert app.db.comprobar() == 1
