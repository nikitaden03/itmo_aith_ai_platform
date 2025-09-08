import logging
import tempfile
from functools import partial
from pathlib import Path
from typing import Any

from src.gpt.ygpt_client import YGPTClient
from src.kafka.consumer import DebugKafkaConsumerClient
from src.kafka.producer import DebugKafkaProducerClient
from src.settings import ConsumerSettings, GPTSettings, ProducerSettings, SttSettings
from src.stt.stt_client import SttClient
from src.stt.utils import get_audio_by_id
from fastapi import FastAPI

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


def run() -> None:
    logger.info("Init consumer")
    consumer = DebugKafkaConsumerClient(ConsumerSettings())

    logger.info("Init producer")
    producer = DebugKafkaProducerClient(ProducerSettings())

    logger.info("Init STT")
    stt_client = SttClient(SttSettings())

    logger.info("Init YGPT")
    gpt_client = YGPTClient(GPTSettings())

    for new_message in consumer.consume_messages():
        user_id, audio_id, text = new_message["user_id"], new_message["audio_id"], new_message["request_type"]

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
        feedback = retry(
            func=partial(gpt_client.generate, speech=audio_text, user_request=text),
            callback=partial(
                producer.produce_message,
                message={"result": "ERROR", "user_id": user_id, "error_msg": "GENERATE_FEEDBACK"},
            ),
            retry_numer=3,
        )
        if feedback == ERROR_RESULT:
            continue

        logger.info("Send feedback for user: %s", user_id)
        producer.produce_message({"result": "SUCCESS", "user_id": user_id, "feedback": feedback})

        temp_dir.cleanup()

    logger.info("Start main loop")


async def startup_event():
    await run()


app = FastAPI(
    title="ai_platform",
    version="0.1.0",
    on_startup=[startup_event]
)
