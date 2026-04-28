from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    api_key_expected: str = "2f5ae96c-b558-4c7b-a590-a501ae1c3f6c"
    jwt_secret: str = "change-me-in-production-use-ssm-or-secrets-manager"
    jwt_algorithm: str = "HS256"
    log_level: str = "INFO"


def get_settings() -> Settings:
    return Settings()
