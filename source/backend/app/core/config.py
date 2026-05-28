from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Dashboard Builder API"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "dashboard"
    POSTGRES_PORT: str = "5432"

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return "sqlite:///./dashboard.db"

    @property
    def ASYNC_SQLALCHEMY_DATABASE_URI(self) -> str:
        return "sqlite+aiosqlite:///./dashboard.db"

    # Security
    SECRET_KEY: str = "supersecretkey_please_change_in_production"
    ENCRYPTION_KEY: str = "FW9yUp0yRl1lVuUv6ZuWbXX4SMWcheXrysMpQ_o8xxM=" # 32 bytes key for fernet

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
