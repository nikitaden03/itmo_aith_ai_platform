from enum import StrEnum
from src.gpt.prompts import UserRequests, get_prompt
from src.settings import GPTSettings
from yandex_cloud_ml_sdk import YCloudML


class YGPTClient:
    def __init__(self, settings: GPTSettings):
        sdk = YCloudML(folder_id=settings.folder_id, auth=settings.auth)
        model = sdk.models.completions(settings.model_name)
        self.model = model.configure(temperature=settings.temperature)

    def generate(self, speech: str, user_request: UserRequests) -> str:
        prompt = get_prompt(user_request)
        filled_prompt = prompt.format(text=speech)
        result = self.model.run(filled_prompt)
        assert len(result) == 1
        return result[0].text
