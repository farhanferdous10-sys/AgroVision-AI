from pathlib import Path
import os
import tempfile
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('YOLO_CONFIG_DIR', tempfile.gettempdir())
os.environ.setdefault('YOLO_AUTOINSTALL', 'false')


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.environ.get('AGROVISION_ENV_FILE', str(ROOT / '.env')), extra='ignore')
    database_url: str = 'sqlite:///' + str(ROOT / 'data.db').replace('\\', '/')
    model_path: str = str(ROOT / 'models' / 'best.pt')
    cors_origins: str = 'http://localhost:5173,http://127.0.0.1:5173'
    gemini_api_key: str = ''
    gemini_model: str = 'gemini-2.5-flash'
    max_upload_bytes: int = 8 * 1024 * 1024
    max_image_pixels: int = 20_000_000
    session_days: int = 30
    torch_threads: int = 2


settings = Settings()
