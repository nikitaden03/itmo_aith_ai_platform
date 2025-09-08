
from src.settings import SttSettings
from speechkit import configure_credentials, creds, model_repository, AudioProcessingType
from pathlib import Path


class SttClient:
    def __init__(self, settings: SttSettings):
        configure_credentials(
            yandex_credentials=creds.YandexCredentials(
                api_key=settings.api_key
            )
        )
        self.model = model_repository.recognition_model()
        self.model.model = settings.api_key
        self.model.language = settings.language
        self.model.audio_processing_type = AudioProcessingType.Full

    def transform_audio(self, path: Path) -> str:
        result = self.model.transcribe_file(path)
        assert len(result) == 1
        return result[0].raw_text
