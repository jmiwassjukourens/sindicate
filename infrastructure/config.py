from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./sindicato.db"
    debug: bool = True
    jwt_secret_key: str = "cambiar-en-produccion-usar-env-jwt-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7  # 7 días

    seed_admin: bool = True
    seed_admin_email: str = "admin@test.com"
    seed_admin_password: str = "admin123"
    seed_admin_nombre: str = "Admin"
    seed_admin_apellido: str = "Sindicato"
    seed_admin_nickname: str = "admin"


settings = Settings()
