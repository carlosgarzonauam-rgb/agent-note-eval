from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    openai_api_key: str = ""
    elevenlabs_api_key: str = ""
    elevenlabs_voice_en: str = "EXAVITQu4vr4xnSDxMaL"  # Sarah — good multilingual voice
    elevenlabs_voice_es: str = "EXAVITQu4vr4xnSDxMaL"
    database_url: str = ""
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
