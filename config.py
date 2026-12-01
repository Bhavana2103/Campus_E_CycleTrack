from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = "campus-ecycletrack-local-development-key"

    DATABASE = str(
        BASE_DIR / "instance" / "campus_ecycle.db"
    )

    UPLOAD_FOLDER = str(
        BASE_DIR / "static" / "uploads"
    )

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024