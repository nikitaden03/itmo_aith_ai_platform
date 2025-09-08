from pathlib import Path

import pydantic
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


class SttSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        env_file=Path.cwd() / ".env",
        env_prefix="STT_",
        case_sensitive=False,
    )

    api_key: str = pydantic.Field()
    language: str = pydantic.Field(default="ru-RU")
    model_name: str = pydantic.Field(default="general")


class GPTSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        env_file=Path.cwd() / ".env",
        env_prefix="GPT_",
        case_sensitive=False,
    )

    folder_id: str = pydantic.Field()
    auth: str = pydantic.Field()
    model_name: str = pydantic.Field(default="yandexgpt")
    temperature: float = pydantic.Field(default=0.5)
