from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    openweather_api_key: str
    fetch_interval_minutes: int = 30
    cities: str = "London,Tokyo,New York,Sydney,Berlin"

    @property
    def city_list(self) -> list[str]:
        return [c.strip() for c in self.cities.split(",")]

    class Config:
        env_file = ".env"


settings = Settings()
