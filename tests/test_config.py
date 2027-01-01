from sqlalchemy.engine import make_url

from app.config import Settings

def test_db_url_handles_special_characters_in_password():
    password = "Password12!@#"
    settings = Settings(DB_USER="user", DB_NAME="testdb", SECRET_KEY="random-secret-key-for-tests-only", DB_PASSWORD=password)

    assert make_url(settings.db_url).password == password