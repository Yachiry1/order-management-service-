from app.config import Settings


def test_settings_accept_database_url() -> None:
    settings = Settings(database_url="sqlite:///./test.db")

    assert settings.database_url == "sqlite:///./test.db"
