from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    app_name: str = "DocMind"
    log_level: str = "INFO"
    debug: bool = False
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_upload_size_mb: int = 10
    upload_directory: str = "data/uploads"


settings = Settings()
