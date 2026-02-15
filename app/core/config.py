from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "KeyEstate API"
    app_env: str = "development"

    database_url: str
    redis_url: str

    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_minutes: int = 60 * 24 * 7

    encryption_key: str

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
