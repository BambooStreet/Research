from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Anthropic
    anthropic_api_key: str = ""
    model_fast: str = "claude-sonnet-4-20250514"
    model_deep: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096

    # Semantic Scholar (optional, raises rate limit)
    s2_api_key: str = ""

    # Database
    db_path: Path = Path.home() / ".research-assistant" / "data.db"

    # Upload
    upload_dir: Path = Path(__file__).resolve().parent / "uploads"
    max_upload_size_mb: int = 50

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
