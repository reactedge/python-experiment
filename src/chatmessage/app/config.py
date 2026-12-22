from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    test_token: SecretStr
    secret: SecretStr
    frontend_url: str
    source: str
    host: str
    port: int
    otel_endpoint: str
    otel_service_name: str
    otel_version: str

    def allowed_origins(self) -> List[str]:
        return [origin.strip() for origin in self.frontend_url.split(",")]

    model_config = SettingsConfigDict(
        env_file=".env"
    )

settings = Settings()

def output_config() -> None:
    config = settings.model_dump_json(
        exclude={"secret"},
        indent=2
    )

    print(
        f"  + [BOOT] Loaded configuration:\n{config}",
        flush=True
    )