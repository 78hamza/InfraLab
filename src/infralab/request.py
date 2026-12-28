from pydantic import BaseModel


class InferenceRequest(BaseModel):
    modelID: str
    messages: list[dict[str, str]]
    temperature: float
    max_tokens: int
