from io import BytesIO
from pathlib import Path
import shutil


def get_audio_by_id(audio_id: str, path: Path) -> BytesIO:
    shutil.copy2("/Users/ni.a.denisov/Desktop/itmo/aith/itmo_aith_ai_platform/.data/test.mp3", path / audio_id)

