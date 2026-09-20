from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    github_client_id: str
    github_client_secret: str
    microsoft_client_id: str
    microsoft_client_secret: str
    server_external_address: str = ""
    frontend_external_address: str = ""
    tomorrowio_api_key : str
    steam_api_key: str
    tomorrowio_secret : str

    class Config:
        env_file = ".env"

    @property
    def backend_base_url(self) -> str:
        return (self.server_external_address or "http://localhost:8080").rstrip("/")

    @property
    def frontend_base_url(self) -> str:
        return (self.frontend_external_address or "http://localhost:8081").rstrip("/")

settings = Settings()
