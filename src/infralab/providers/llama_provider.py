from infralab.schema.inference_schema_models import (
    InferenceRequest,
    InferenceProvider,
    InferenceResponse
)
from infralab.schema.llm_models_schema import Model


import httpx
from typing import ClassVar, Any
import json

from typing_extensions import Iterator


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
        request: InferenceRequest) -> dict[str, Any]:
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
        return payload

    def _parse_response(self, response: dict[str, Any]) -> InferenceResponse:
        text = response['choices'][0]['message']['content']
        model = response['model']
        token_counts = {
            'prompt_tokens': response['usage']['prompt_tokens'],
            'completion_tokens': response['usage']['completion_tokens'],
            'total_tokens': response['usage']['total_tokens']
        }
        finish_reason = response['choices'][0]['finish_reason']

        return InferenceResponse(
            text=text,
            model=model,
            token_counts=token_counts,
            finish_reason=finish_reason
        )

    def generate(self, request: InferenceRequest) -> InferenceResponse:
        """
        Generate the content

        Att:
            - request: InferenceRequest object

        Return:
            InferenceRespense
        """
        payload = self._build_payload(request)
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
            response = client.post(self.GENERATE_ENDPOINT, json=payload)
            response.raise_for_status()

        return self._parse_response(response.json())

    def _parse_stream_response(self, response: Any):
        for line in response.iter_lines():
            l = line.removeprefix('data: ').strip('\n')
            if l == "[DONE]":
                break
            else:
                if not l:
                    continue
                to_json = json.loads(l)
                if 'content' not in to_json['choices'][0]['delta']:
                    continue
                content = to_json['choices'][0]['delta']['content']
                yield content

    def stream(self, request: InferenceRequest) -> Iterator[str]:
        """streams the tokens generation output with the flag stream"""
        if request.stream is not True:
            raise ValueError("stream flag should be True")
        payload = self._build_payload(request)
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
                with client.stream(
                    'POST',
                    self.GENERATE_ENDPOINT,
                    json=payload
                ) as response:
                    response.raise_for_status()
                    yield from self._parse_stream_response(response)

    def _parse_models(self, models_data: list[dict[str, Any]]) -> list[Model]:
        models: list[Model] = []

        for i in models_data:
            id = i['id']
            owned_by = i['owned_by']
            loading_status = i['status']['value']
            input_modalities = i['architecture']['input_modalities'][0]
            output_modalities = i['architecture']['output_modalities'][0]
            context_length = i['context_length']

            models.append(Model(
                id=id,
                owned_by=owned_by,
                loading_status=loading_status,
                input_modalities=input_modalities,
                output_modalities=output_modalities,
                context_length=context_length
            ))

        return models

    def list_models(self) -> list[Model]:
        """
        List models available

        Return:
            list of Model pydantic objects
        """
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
            response = client.get(self.MODELS_ENDPOINT)
            response.raise_for_status()

            models_data = response.json()
            return self._parse_models(models_data['data'])

    def health_check(self) -> bool:
        """
        Checking health of the model.

        Return:
            bool
        """
        with httpx.Client(base_url=self.base_url,
            timeout=self.timeout) as client:
                response = client.get(self.HEALTH_ENDPOINT)
                response.raise_for_status()

                status = response.json()
                return status['status'].lower() == 'ok'
