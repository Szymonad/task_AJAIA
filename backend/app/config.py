import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data.db")
# Neon/Render hand out postgres:// URLs; SQLAlchemy needs an explicit driver.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

FRONTEND_DIST = os.getenv("FRONTEND_DIST", os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-me")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
SESSION_MAX_AGE = 7 * 24 * 3600

MAX_UPLOAD_BYTES = 2 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_BYTES = 20 * 1024 * 1024  # zip-bomb guard
IMPORT_EXTENSIONS = (".txt", ".md", ".docx")
# Saved content limit; imports must fit under it too, or the new document could never be saved.
MAX_CONTENT_CHARS = 1_000_000
