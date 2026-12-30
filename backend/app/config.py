from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    gemini_api_key: str = ""
    llm_provider: str = "auto"  # auto | openai | gemini | local
    openai_model: str = "gpt-4o-mini"
    gemini_model: str = "gemini-2.0-flash"

    adzuna_app_id: str = ""
    adzuna_app_key: str = ""

    database_url: str = "sqlite:///./career_assistant.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
