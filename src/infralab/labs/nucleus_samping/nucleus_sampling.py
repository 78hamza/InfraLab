from infralab.schema.inference_schema_models import (
    InferenceRequest,
    InferenceProvider
)
from infralab.providers.llama_provider import LlamaCppProvider
from typing import Any


import json
import os


FILE_PATH = "labs/nucleus_sampling_lab_config.json"
OUTPUT_PATH = "results.jsonl"


def load_file(file_path: str) -> dict[str, Any]:
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError as e:
        print(e)
        return {}


RUNS = 5
REQUEST_FIELDS: dict[str, Any] = load_file(FILE_PATH)
LLAMA_ADAPTER = LlamaCppProvider(
        base_url="http://localhost:9931",
        api_key="",
        timeout=90,
        http_client=''
)


def write_results(res: list[dict[str, Any]]) -> None:
    try:
        with open(OUTPUT_PATH, 'w') as f:
            for record in res:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

        print(f"Results in: {OUTPUT_PATH}")
    except PermissionError as e:
        print(e)
        exit(1)


def nucleus_sampling() -> None:
    """
    nucleus sampling lab, where i test the influence of top-p parameter
    on the output diversity and instruction following.

    I write the results in jsonl
    """
    res: list[dict[str, Any]] = []

    for i in range(len(REQUEST_FIELDS['top_p'])):
        request = InferenceRequest(
            modelID=REQUEST_FIELDS['modelID'],
            messages=REQUEST_FIELDS['messages'],
            temperature=REQUEST_FIELDS['temperature'],
            max_tokens=REQUEST_FIELDS['max_tokens'],
            top_p=REQUEST_FIELDS['top_p'][i],
            stream=REQUEST_FIELDS['stream'],
        )
        for _ in range(RUNS):
            res.append(
                LLAMA_ADAPTER.generate(request).model_dump(exclude_none=True)
            )

    write_results(res)


if __name__ == "__main__":
    nucleus_sampling()
