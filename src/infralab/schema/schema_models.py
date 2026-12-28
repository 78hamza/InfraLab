from pydantic import BaseModel
from abc import ABC, abstractmethod


class InferenceRequest(BaseModel):
    modelID: str
    messages: list[dict[str, str]]
    temperature: float
    max_tokens: int
    top_p: float


class InferenceProvider(BaseModel):
    """
    Pydantic Base Class InferenceProvider.
    """
    base_url: str
    api_key: str
    timeout: int
    http_client: str

    @abstractmethod
    def generate(self, request: InferenceRequest, stream: bool) -> InferenceRespense:
        pass

    @abstractmethod
    def stream(self):
        pass

    @abstractmethod
    def list_models(self):
        pass

    @abstractmethod
    def health_check(self):
        pass

class InferenceRespense(BaseModel):
    text: str
    model: str
    token_counts: dict[str, int]
    finish_reason: str
