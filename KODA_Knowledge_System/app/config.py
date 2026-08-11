from pathlib import Path

# Thư mục gốc của project
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Đường dẫn database SQLite
DATABASE_PATH = (
    PROJECT_ROOT /
    "database" /
    "production" /
    "koda_knowledge_system.db"
)
# Cấu hình chung
APP_NAME = "KODA Knowledge System"
APP_VERSION = "1.0.0"