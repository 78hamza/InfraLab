from infralab.schema.schema_models import (InferenceProvider, InferenceRequest)
from infralab.providers.llama_provider import LlamaCppProvider

def main():
    # later i will setup like a template for the message
    messages = [
        {'role': 'user', 'content': 'what LoRA stand for in ai applications'}
    ]
    request = InferenceRequest(
        modelID='bartowski/Llama-3.2-1B-Instruct-GGUF:Q4_K_M',
        messages=messages,
        temperature=0.6,
        max_tokens=1024,
        top_p=0.75
    )

    llama_adapter = LlamaCppProvider(
        base_url="http://localhost:9931",
        api_key="",
        timeout=90,
        http_client=''
    )

    generation_response = llama_adapter.generate(request, stream=False)
    print(generation_response.model_dump(exclude_none=True))


if __name__ == "__main__":
    main()
