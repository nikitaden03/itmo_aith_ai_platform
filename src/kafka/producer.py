import json
import logging
from typing import Any

from confluent_kafka import Producer

from src.settings import ProducerSettings

logger = logging.getLogger(__name__)


class KafkaProducerClient:
    def __init__(self, producer_settings: ProducerSettings) -> None:
        cfg = producer_settings.as_config()
        self.topic = cfg.pop("topic")
        self.producer = Producer(**cfg)

    def produce_message(self, message: dict[str, Any]) -> None:
        try:
            self.producer.produce(self.topic, json.dumps(message).encode("utf-8"))
            self.producer.flush()
        except Exception as e:
            logger.exception("Error: %s", e)


class DebugKafkaProducerClient:
    def __init__(self, producer_settings: ProducerSettings) -> None:
        pass

    def produce_message(self, message: dict[str, Any]) -> None:
        logger.warning(message)
