from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "multi_publish.db"
COOKIES_DIR = DATA_DIR / "cookies"
IMAGES_DIR = DATA_DIR / "images"
MOCK_OUTPUT_DIR = DATA_DIR / "mock_output"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"

DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"
