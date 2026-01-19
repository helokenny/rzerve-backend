from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Appointment Booking App"
    API_V1_STR: str = "/api/v1"

    DATABASE_URL: str
    JWT_SECRET: str

    EMAIL_FROM: str
    EMAIL_PROVIDER_API_KEY: str

    ACCESS_TOKEN_EXPIRE_MINUTES: str
    REFRESH_TOKEN_EXPIRE_DAYS: str

    model_config = ConfigDict(
        env_file=".env",
        extra="forbid",  # explicit is good
    )

settings = Settings()
