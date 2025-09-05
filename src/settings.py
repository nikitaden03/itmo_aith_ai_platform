from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class ConsumerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        env_file=Path.cwd() / ".env",
        env_prefix="CONSUMER_",
        case_sensitive=False,
    )
    
    # TODO


class ProducerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        env_file=Path.cwd() / ".env",
        env_prefix="PRODUCER_",
        case_sensitive=False,
    )
    
    # TODO