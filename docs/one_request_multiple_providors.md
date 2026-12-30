# InferLab | Provider abstraction
**Goal** — Switch inference engines without rewriting the application.

## The contract
`provider.generate(request) → InferenceResponse` 

| Component | Responsibility | Contents |
| ----- | ----- | ----- |
| InferenceRequest | Describe one generation | model, messages, optional temperature and max_tokens |
| InferenceProvider | Define the operation | generate(request). Add stream() later. |
| InferenceResponse | Return a consistent result | text, model, optional finish_reason and token counts |
The **adapter** implements the provider interface. It owns the URL, credentials and timeout, builds the HTTP request and translates the reply.

## First experiment
1. **Discover** — Pick a model ID from `GET /v1/models`.
2. **Generate** — Send “What is a KV cache?” to `POST /v1/chat/completions` with streaming off.
3. **Normalize** — Map `choices[0].message.content` to `text`. Keep missing metrics as `None`.
4. **Verify** — Swap in a fake provider. The same application should display its answer unchanged.
## Next
Add streaming, measure time to first token, then compare two models on the same prompts.

**Study order** — Adapter pattern → Python Protocol → dependency injection.

# Canvas:

```
title InferLab | One generation
direction down
App [label: "Application", color: gray]
Request [label: "InferenceRequest", color: blue] {
  Input [label: "model + messages"]
  Options [label: "temperature + max_tokens"]
}
Provider [label: "InferenceProvider", color: purple] {
  Generate [label: "generate(request)"]
  Local [label: "llama.cpp adapter"]
  Fake [label: "Test adapter"]
}

Response [label: "InferenceResponse", color: green] {
  Output [label: "text + model"]
  Usage [label: "token counts + finish reason"]
}
App > Request: build
Request > Generate: pass
Generate > Local: local run
Generate > Fake: test run
Local > Server [label: "llama-server", color: orange]: HTTP POST
Server > Parse [label: "Adapter reads JSON", color: purple]
Parse > Response: normalize
Fake > Response: fixed reply
Response > Display [label: "Application displays text", color: gray]
```
