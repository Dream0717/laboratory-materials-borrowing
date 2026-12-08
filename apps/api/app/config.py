from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT_DIR / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "laboratory-materials-borrowing"
    data_dir: Path = DATA_DIR
    database_url: str = f"sqlite:///{(DATA_DIR / 'app.db').as_posix()}"
    bootstrap_admin_username: str = "admin"
    bootstrap_admin_password: str = "admin123"
    secret_key: str = "dev-change-me"
    access_token_expire_minutes: int = 60 * 24
    cloud_log_interval_minutes: int = 60
    github_log_token: str | None = None


settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
(settings.data_dir / "logs").mkdir(parents=True, exist_ok=True)
(settings.data_dir / "uploads").mkdir(parents=True, exist_ok=True)