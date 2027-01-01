# M3 — Sampling and Decoding Experiments

## Objective

Understand how sampling parameters influence LLM generation,
output diversity, consistency and instruction following.

## Environment

- Inference engine: llama.cpp
- Model: Llama-3.2-1B-Instruct
- Quantization: Q4_K_M
- Client: InfraLab
- Endpoint: POST /v1/chat/completions

---

## 1. Temperature

### Concept

Temperature controls the randomness of token selection by
scaling logits before applying softmax.

$$
P(x_i) = \frac{e^{z_i/T}}{\sum_j e^{z_j/T}}
$$

- Low temperature concentrates probability on likely tokens.
- High temperature increases the probability of less likely tokens.

### Experiment

| Temperature | Observation |
|-------------|-------------|
| 0.3 | Predictable generation |
| 0.7 | Similar opening with different scenarios |
| 1.0 | Greater variation in generated ideas |
| 1.5 | More diverse vocabulary and scenarios |
| 2.5 | Less conventional generation |

### Findings

- The first three samples shared the same opening sentence.
- Higher temperature introduced more variation.
- Increased randomness does not guarantee creativity.
- All sampled responses reached the 150-token limit.

---

## 2. Top-p — Nucleus Sampling

### Concept

Top-p restricts token selection to the smallest set of
highest-probability tokens whose cumulative probability
reaches or exceeds the configured threshold.

The remaining probabilities are renormalized, followed
by weighted random sampling.

### Example

| Token | Probability | Cumulative |
|-------|-------------|------------|
| City | 0.50 | 0.50 |
| Robot | 0.25 | 0.75 |
| Earth | 0.15 | 0.90 |
| Ocean | 0.07 | 0.97 |
| Banana | 0.03 | 1.00 |

With top_p = 0.9, the eligible tokens are City, Robot and Earth.

### Experimental Configuration

- Temperature: 0.8
- Maximum tokens: 32
- Runs per configuration: 5
- Total generations: 20

### Results

| Top-p | Unique outputs | Unique output ratio |
|-------|----------------|---------------------|
| 0.1 | 1/5 | 20% |
| 0.5 | 5/5 | 100% |
| 0.9 | 5/5 | 100% |
| 1.0 | 5/5 | 100% |

Results assume the recorded generations follow the planned order.

### Findings

- Top-p 0.1 produced five identical generations.
- Higher thresholds allowed greater output variation.
- Different outputs can still share vocabulary and structure.
- All 20 generations reached the configured token limit.

---

## 3. Temperature vs Top-p

| Temperature | Top-p |
|-------------|-------|
| Scales logits | Filters token candidates |
| Controls probability distribution | Controls cumulative probability threshold |
| Influences randomness | Restricts eligible tokens |

Both parameters operate during decoding without modifying
the model's weights.

## 4. Limitations

- Small experimental sample size.
- Truncated generations.
- Missing configuration metadata in JSONL records.
- Output uniqueness does not measure semantic diversity.
- Instruction-following performance requires further evaluation.

## 5. Engineering Improvements

- Include experimental configuration in each JSONL record.
- Record seeds for reproducibility.
- Automate evaluation metrics.
- Track generation latency and throughput.
- Compare results across different models and quantizations.

## 6. Next Milestone

M4 — Model Lifecycle Management

- Model registry
- Dynamic loading and unloading
- Resource monitoring
- Model state synchronization
- Model eviction policies
