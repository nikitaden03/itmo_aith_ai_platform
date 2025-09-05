import logging

from src.gpt.dummy import get_feedback
from src.kafka.consumer import KafkaConsumerClient
from src.kafka.producer import KafkaProducerClient
from src.settings import ConsumerSettings, ProducerSettings
from src.stt.dummy import transform_audio
from src.stt.utils import get_audio_by_id

logger = logging.getLogger(__name__)


def run():
    logger.info("Init consumer")
    consumer = KafkaConsumerClient(ConsumerSettings())
    
    logger.info("Init producer")
    producer = KafkaProducerClient(ProducerSettings())
    
    for new_message in consumer.consume_messages():
        user_id, audio_id, text = new_message["user_id"], new_message["audio_id"], new_message["request_message"]
        
        logger.info("Get audio by id: %s", audio_id)
        audio = get_audio_by_id(audio_id)
        
        logger.info("Transform audio: %s", audio_id)
        audio_text = transform_audio(audio)
        
        logger.info("Generate feedback: %s", audio_id)
        feedback = get_feedback(audio_text, text)
        
        logger.info("Send feedback for user: %s", user_id)
        producer.produce_message({"user_id": user_id, "feedback": feedback})
    
    logger.info("Start main loop")


if __name__ == '__main__':
    run()
