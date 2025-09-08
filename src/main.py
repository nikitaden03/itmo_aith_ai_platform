import logging
import tempfile
from functools import partial
from pathlib import Path
from typing import Any

from src.gpt.dummy import get_feedback
from src.kafka.consumer import KafkaConsumerClient
from src.kafka.producer import KafkaProducerClient
from src.settings import ConsumerSettings, ProducerSettings, SttSettings
from src.stt.stt_client import SttClient
from src.stt.utils import get_audio_by_id

logger = logging.getLogger(__name__)


ERROR_RESULT = "ERROR_RESULT"


def retry(func: Any, callback: Any, retry_numer: int = 3) -> Any:
    for _ in range(retry_numer):
        try:
            return func()
        except Exception as e:
            logger.exception(e)
            callback()
            return ERROR_RESULT


def main() -> None:
    logger.info("Init consumer")
    consumer = KafkaConsumerClient(ConsumerSettings())

    logger.info("Init producer")
    producer = KafkaProducerClient(ProducerSettings())

    logger.info("Init STT")
    stt_client = SttClient(SttSettings())

    for new_message in consumer.consume_messages():
        user_id, audio_id, text = new_message["user_id"], new_message["audio_id"], new_message["request_message"]

        temp_dir = tempfile.TemporaryDirectory()
        temp_name = Path(temp_dir.name)

        logger.info("Get audio by id: %s", audio_id)
        get_audio_res = retry(
            func=partial(get_audio_by_id, audio_id=audio_id, path=temp_name),
            callback=partial(
                producer.produce_message,
                message={"result": "ERROR", "user_id": user_id, "error_msg": "GET_AUDIO"},
            ),
            retry_numer=3,
        )
        if get_audio_res == ERROR_RESULT:
            continue

        logger.info("Transform audio: %s", audio_id)
        audio_text = retry(
            func=partial(stt_client.transform_audio, path=temp_name / audio_id),
            callback=partial(
                producer.produce_message,
                message={"result": "ERROR", "user_id": user_id, "error_msg": "AUDIO_TO_TEXT"},
            ),
            retry_numer=3,
        )
        if audio_text == ERROR_RESULT:
            continue

        logger.info("Generate feedback: %s", audio_id)
        feedback = get_feedback(audio_text, text)

        logger.info("Send feedback for user: %s", user_id)
        producer.produce_message({"result": "SUCCESS", "user_id": user_id, "feedback": feedback})

        temp_dir.cleanup()

    logger.info("Start main loop")


if __name__ == "__main__":
    main()
