"""Configuration management for NCEA ETL pipeline."""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Base URLs for data sources
    defra_base_url: str = "https://environment.data.gov.uk"
    defra_api_url: str = "https://environment.data.gov.uk/api"

    # Local paths
    data_dir: Path = Path("data")
    raw_dir: Path = Path("data/raw")
    processed_dir: Path = Path("data/processed")

    # Download settings
    download_timeout: int = 300  # seconds
    chunk_size: int = 8192  # bytes

    class Config:
        env_prefix = "NCEA_"
        env_file = ".env"


settings = Settings()


def ensure_directories() -> None:
    """Create data directories if they don't exist."""
    settings.raw_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
