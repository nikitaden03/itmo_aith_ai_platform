import json
import logging
from typing import Any, Iterator

from confluent_kafka import Consumer, KafkaError

from src.settings import ConsumerSettings

logger = logging.getLogger(__name__)


class KafkaConsumerClient:
    def __init__(self, consumer_settings: ConsumerSettings) -> None:
        self.consumer = Consumer(**consumer_settings.as_config())
    
    def subscribe_to_topic(self, topic):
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
                        logger.error("Error: %s", message.error())
                        break
                
                yield self.handle_message(message)
        
        except Exception as e:
            logger.error("Error: %s", e)
            raise e
        
        finally:
            self.consumer.close()
    
    @staticmethod
    def handle_message(message: Any) -> dict[str, Any]:
        try:
            data = json.loads(message.value().decode('utf-8'))
            return data
        except Exception as e:
            logger.error("Error: %s", e)
            raise e
