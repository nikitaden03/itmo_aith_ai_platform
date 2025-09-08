import json
import logging
from collections.abc import Iterator
from typing import Any
from time import sleep

from confluent_kafka import Consumer, KafkaError

from src.settings import ConsumerSettings

logger = logging.getLogger(__name__)


class KafkaConsumerClient:
    def __init__(self, consumer_settings: ConsumerSettings) -> None:
        cfg = consumer_settings.as_config()
        topic = cfg.pop("topic")
        self.consumer = Consumer(**cfg)
        self.subscribe_to_topic(topic)

    def subscribe_to_topic(self, topic: str):
        self.consumer.subscribe([topic])

    def consume_messages(self) -> Iterator[dict[str, Any]]:
        try:
            while True:
                message = self.consumer.poll(1.0)
                if message is None:
                    continue

                if message.error():
                    if message.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.exception("Error: %s", message.error())
                        break

                yield self.handle_message(message)

        except Exception as e:
            logger.exception("Error: %s", e)
            raise e

        finally:
            self.consumer.close()

    @staticmethod
    def handle_message(message: Any) -> dict[str, Any]:
        try:
            data = json.loads(message.value().decode("utf-8"))
            return data
        except Exception as e:
            logger.exception("Error: %s", e)
            raise e


class DebugKafkaConsumerClient:
    def __init__(self, consumer_settings: ConsumerSettings):
        pass

    def consume_messages(self) -> Iterator[dict[str, Any]]:
        while True:
            yield {"user_id": "1", "audio_id": "2", "request_type": "GENERAL"}
            sleep(30)
