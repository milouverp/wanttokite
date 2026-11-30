from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://kite:kite@localhost:5432/wanttokite"
    cors_origins: list[str] = ["http://localhost:3000"]
    seed_dir: Path = REPO_ROOT / "data" / "seed"


@lru_cache
def get_settings() -> Settings:
    return Settings()
