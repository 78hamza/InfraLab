from pydantic import BaseModel


class Model(BaseModel):
    id: str
    owned_by: str
    loading_status: str
    input_modalities: str
    output_modalities: str
    context_length: int
    