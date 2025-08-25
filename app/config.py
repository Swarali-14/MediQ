import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

# Load environment variables from a .env file if present
load_dotenv()


def _bool(env_value: Optional[str], default: bool = False) -> bool:
    if env_value is None:
        return default
    return env_value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class OCRSettings:
    # Path to the Tesseract executable. If None, rely on system PATH.
    tesseract_cmd: Optional[str] = os.getenv("TESSERACT_CMD")
    # Languages, e.g., "eng+hin"
    languages: str = os.getenv("OCR_LANGS", "eng+hin")
    # PSM and OEM defaults
    psm: int = int(os.getenv("OCR_PSM", "6"))
    oem: int = int(os.getenv("OCR_OEM", "3"))
    # Optional character whitelist
    char_whitelist: Optional[str] = os.getenv("OCR_CHAR_WHITELIST")
    # Whether to use OpenCV preprocessing
    use_preprocessing: bool = _bool(os.getenv("OCR_USE_PREPROCESSING", "1"))
    # Resize factor for preprocessing (e.g., 2)
    resize_factor: float = float(os.getenv("OCR_RESIZE_FACTOR", "2.0"))
    # Threshold method: "otsu", "adaptive", or "none"
    threshold_method: str = os.getenv("OCR_THRESHOLD", "otsu")


@dataclass(frozen=True)
class DatabaseSettings:
    # SQLite file path
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/receipts.db")
    # Ensure directory exists on startup
    ensure_dirs: bool = _bool(os.getenv("DB_ENSURE_DIRS", "1"))


@dataclass(frozen=True)
class APISettings:
    # Enable CORS for all origins in dev
    enable_cors_all: bool = _bool(os.getenv("ENABLE_CORS_ALL", "1"))


@dataclass(frozen=True)
class Settings:
    ocr: OCRSettings = OCRSettings()
    db: DatabaseSettings = DatabaseSettings()
    api: APISettings = APISettings()


settings = Settings()