from infralab.schema.schema_models import InferenceRequest
from infralab.schema.schema_models import (InferenceProvider, InferenceRespense)
import httpx
from typing import ClassVar, Any


class LlamaCppProvider(InferenceProvider):
    """
    Llama.cpp inference engine adapter.

    endpoints map:
        - /health : check server availability
        - /v1/models : retrieve available models
        - /v1/chat/completions : generate the responses
        - /completion : Native llama.cpp text completion
        - /tokenize : convert text into tokens
        - /detokenize : convert tokens into text
        - /v1/embeddings : generate embeddings
        - /metrics : retrieve performance metrics when enabled
        - /props : retrieve server properties
    """

    GENERATE_ENDPOINT: ClassVar[str] = "/v1/chat/completions"
    HEALTH_ENDPOINT: ClassVar[str] = "/health"
    MODELS_ENDPOINT: ClassVar[str] = "/v1/models"

    def _build_payload(self,
        request: InferenceRequest, stream: bool) -> dict[str, Any]:
        """
        Build the payload for the text generation.

        Architecture of the payload:
            - model: str -> select the model
            - messages: array -> provide conversation context
            - temperature: float -> control sampling randomness
            - max_tokens: int -> limit generated tokens
            - top_p: float -> Restrict token candidates by cumulative proba
            - stream: bool -> enable incremetal responses

        messages structure:
            - system: define model behavior and instructions
            - user: provide user's input
            - assistant: include previous model responses
            - tool: provide tool execution results
        """
        payload = request.model_dump(exclude_none=True)
        payload['model'] = payload.pop('modelID')
        payload['stream'] = stream
        return payload

    def _parse_response(self, response: dict[str, Any]) -> InferenceRespense:
        text = response['choices'][0]['message']['content']
        model = response['model']
        token_counts = {
            'prompt_tokens': response['usage']['prompt_tokens'],
            'completion_tokens': response['usage']['completion_tokens'],
            'total_tokens': response['usage']['total_tokens']
        }
        finish_reason = response['choices'][0]['finish_reason']

        return InferenceRespense(
            text=text,
            model=model,
            token_counts=token_counts,
            finish_reason=finish_reason
        )

    def generate(self, request: InferenceRequest, stream: bool=False) -> InferenceRespense:
        """
        Generate the content

        Att:
            - request: InferenceRequest object

        Return:
            InferenceRespense
        """
        payload = self._build_payload(request, stream)
        if stream:
            return self.stream(payload)
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
            response = client.post(self.GENERATE_ENDPOINT, json=payload)
            response.raise_for_status()

        return self._parse_response(response.json())

    def stream(self, payload: dict[str, Any]) -> InferenceRespense:
        """streams the tokens generation output with the flag stream"""
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
                response = client.post(self.GENERATE_ENDPOINT, json=payload)
                response.raise_for_status()

        return self._parse_response(response.json())

    def list_models(self):
        pass

    def health_check(self):
        pass
