import secrets
from pathlib import Path
from typing import List, Union

from pydantic import field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application Settings (Load from .env)"""

    # ==================== #
    #      Core Config      #
    # ==================== #
    APP_NAME: str = "AD_caregiver"
    DEBUG: bool = False
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # 我们应该没有必要生成应用的API API_V1_STR = "/api/v1"

    # ==================== #
    #   Voice Service Config  #
    # ==================== #
    TTS_API_KEY: str = ""
    TTS_BASE_URL: str = "https://api.siliconflow.cn/v1"

    # ==================== #
    #  Chat Engine Config   #
    # ==================== #
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1/chat/completions"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_TIMEOUT_SECONDS: float = 45.0
    GOOGLE_API_KEY: str = ""

    # ==================== #
    #    Database Config    #
    # ==================== #
    DATABASE_URI: str = "mysql+pymysql://root:password@localhost/app_db"
    DB_HOST: str = "localhost"
    DB_USER: str = "root"
    DB_PASSWORD: str = "password"
    DB_NAME: str = "app_db"
    DB_PORT: int = 3306
    DB_CHARSET: str = "utf8mb4"
    LEGACY_MYSQL_ENABLED: bool = False

    # ==================== #
    #      CORS Config      #
    # ==================== #
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:5173"]

    # The new care-assistant module uses an isolated SQLite database so it can
    # be demonstrated without changing or requiring the legacy MySQL schema.
    CARE_DATABASE_PATH: str = str(Path(__file__).resolve().parents[1] / "data" / "care_assistant.db")
    CARE_MAX_SOURCE_CHARS: int = 50000

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    model_config = {
        "case_sensitive": True,
        "env_file": str(Path(__file__).resolve().parents[1] / ".env"),
        "env_file_encoding": "utf-8"
    }


# Global settings instance
settings = Settings() 
