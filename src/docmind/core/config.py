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
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection_name: str = "documents"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    anthropic_api_key: str = ""
    generation_model: str = "claude-haiku-4-5"


settings = Settings()
