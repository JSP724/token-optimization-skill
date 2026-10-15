# Provider controls: verify before use

Living checklist, not a price/feature matrix. Models, fields, retention, cached-token rates and availability change. API capabilities are not automatically available in Codex/ChatGPT plans or other clients.

## OpenAI API

- Check the [model catalog](https://developers.openai.com/api/docs/models) and [deprecation notices](https://developers.openai.com/api/docs/deprecations); do not hard-code a model recommendation in a reusable skill.
- Check [reasoning controls](https://developers.openai.com/api/docs/guides/reasoning), [Responses API](https://platform.openai.com/docs/api-reference/responses), and [response-length guidance](https://help.openai.com/en/articles/5072518-controlling-the-length-of-completions) for supported fields and output truncation behavior.
- Verify [prompt caching](https://openai.com/index/api-prompt-caching/) thresholds/retention and [Batch API](https://developers.openai.com/api/docs/guides/batch) eligibility/pricing for the selected endpoint.
- Usage fields can separate input/output/reasoning/cache categories depending on endpoint/model. Prefer actual response usage to estimates.

## Anthropic API

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching): check cacheable content, TTL, write/read pricing and per-model support.
- Inspect usage fields for cache reads/writes. Do not extrapolate API controls to Claude Code without checking that surface.

## Google Gemini API

- [Context caching](https://ai.google.dev/gemini-api/docs/caching) and [optimization/inference](https://ai.google.dev/gemini-api/docs/optimization): verify implicit/explicit cache availability, minimums, TTL, pricing and batch/flex behavior by model.

## Self-hosted inference

Possible levers include prefix/KV cache, quantization, pruning, distillation, speculative decoding, batching/continuous batching, and GPU utilization. Some reduce compute/latency but not logical token counts. Benchmark quality, throughput, tail latency, memory, and concurrency against deployment costs.

## Before changing a production control

Record exact model/provider/endpoint, currently supported fields, baseline usage and quality, cache isolation/invalidation, truncation/error handling, and rollback path. Recheck official docs at the time of deployment.

