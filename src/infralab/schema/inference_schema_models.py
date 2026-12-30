from pydantic import BaseModel
from abc import ABC, abstractmethod
from typing import Any

from typing_extensions import Iterator


from infralab.schema.llm_models_schema import Model


class InferenceRequest(BaseModel):
    modelID: str
    messages: list[dict[str, str]]
    temperature: float
    max_tokens: int
    top_p: float
    stream: bool = False


class InferenceProvider(BaseModel):
    """
    Pydantic Base Class InferenceProvider.
    """
    base_url: str
    api_key: str
    timeout: int
    http_client: str

    @abstractmethod
    def generate(self, request: InferenceRequest) -> InferenceResponse:
        pass

    @abstractmethod
    def stream(self, request: InferenceRequest) -> Iterator[str]:
        pass

    @abstractmethod
    def list_models(self) -> list[Model]:
        pass

    @abstractmethod
    def health_check(self) -> bool:
        pass

class InferenceResponse(BaseModel):
    text: str
    model: str
    token_counts: dict[str, int]
    finish_reason: str
