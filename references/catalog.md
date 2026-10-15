# Token-optimization catalog

This is a practical taxonomy. “All methods” is open-ended, so the project groups the known levers by where tokens are created or transmitted.

## 1. Visible output

**Low risk:** direct answer; no greeting; no restating the prompt; compact bullets; fixed templates; tables; terse status lines; omit narration and duplicate summaries; use IDs/paths instead of prose; ask one focused question; stop after the requested artifact.

**API controls:** `max_output_tokens` / `max_completion_tokens`, stop sequences, structured outputs, schema-constrained fields, provider verbosity controls, and lower reasoning effort where the model supports it. A cap bounds output but can truncate a correct answer; test the floor.

**Caveman/neanderthal style:** an instruction-level compression of visible language. Useful for status, routine explanations, review comments, and repetitive agent chatter. Not a universal cost cure: hidden reasoning and input context are unaffected.

## 2. Prompt and instruction compression

- Remove duplicated rules, motivational prose, examples that do not disambiguate, and contradictory instructions.
- Prefer one canonical policy plus a short decision table over repeated natural-language paragraphs.
- Use abbreviations only when defined and stable.
- Replace prose serialization with compact typed records or key-value blocks when the model reliably understands them.
- Use a small local compressor or extractive algorithm for repeated long prompts.
- Use LLMLingua / LongLLMLingua / LLMLingua-2 when the prompt is very large and quality has an evaluation harness. These methods can achieve high compression ratios, but preprocessing cost and information loss may erase the gain.
- Distill a stable prompt into a smaller model, fine-tune a task-specific model, or encode durable behavior in model weights when the task distribution is stable and volume justifies training.

## 3. Conversation and memory

- Keep only the last N turns plus a task state.
- Summarize completed branches; preserve decisions, constraints, unresolved questions, file paths, and evidence.
- Replace raw transcripts with structured state and fetch details on demand.
- Compact before the context limit; do not wait for provider truncation.
- Drop stale tool results after extracting the facts that remain relevant.
- Use separate subcontexts for independent subtasks; merge only final artifacts and decisions.

Risk: summaries can silently omit edge cases. Keep a source pointer or allow rehydration from the original transcript.

## 4. Files, code, and repositories

- Search by symbol/path before reading; read ranges instead of entire files.
- Use AST/symbol indexes, dependency graphs, and test selection to expose relevant code.
- Ignore generated files, vendored dependencies, build artifacts, binaries, lockfiles, and secrets unless needed.
- Summarize directory trees; include exact diffs only at review/patch time.
- Ask tools for machine-readable narrow fields, not human-oriented full reports.
- Keep a compact repository map and refresh only affected areas.

## 5. Shell and tool output

Deterministic transport filters are usually safer than model summarization:

- strip ANSI colors and blank lines;
- collapse consecutive duplicate lines;
- preserve errors, warnings, exit status, changed paths, and test summary;
- keep bounded head/tail sections;
- group repeated log lines by signature and count;
- use `--quiet`, `--short`, `--porcelain`, `--name-only`, `--format`, `--json` with a narrow projection;
- paginate or query instead of dumping a full dataset;
- redact secrets before output reaches the model.

Do not filter away the evidence needed to reproduce a failure. Keep an escape hatch for raw output.

## 6. Tool schemas and MCP

Tool descriptions and JSON Schemas are input tokens on every relevant call. Reduce them by:

- exposing only tools needed for the current task;
- lazy-loading tool groups after intent is known;
- shortening descriptions while keeping side effects, required fields, defaults, units, and failure modes;
- replacing verbose schemas with compact signatures only when the client supports it safely;
- separating read and write tools and requiring confirmation for destructive tools;
- returning narrow fields and pagination tokens;
- caching stable tool definitions.

Schema compression can cause invalid arguments or unsafe calls. Validate every call at the server boundary.

## 7. RAG and external context

- metadata filter → hybrid retrieval → rerank → deduplicate → evidence selection;
- chunk by semantic boundaries, not only fixed character count;
- store summaries and source IDs; fetch full text only for cited evidence;
- use contextual compression, extractive sentence selection, or passage-level distillation;
- avoid sending duplicate chunks and boilerplate headers;
- separate retrieval context from instructions to reduce prompt-injection risk.

Measure answer recall and citation correctness, not only token reduction.

## 8. Reuse and caching

- response cache for identical or normalized requests;
- semantic cache for equivalent requests, with invalidation and tenant isolation;
- provider prompt/context caching for repeated prefixes or documents;
- KV/prefix caching in self-hosted inference;
- cache embeddings, retrieval results, tool schemas, and deterministic transformations;
- batch offline requests and evaluations;
- use asynchronous/batch pricing when latency permits.

Caching reduces billed or computed input; it does not necessarily reduce logical prompt size. Preserve stable prefixes and watch cache misses, TTL, invalidation, and privacy requirements.

## 9. Model, decoding, and workflow

- route easy tasks to small/fast models and hard tasks to frontier models;
- use predictive routing, confidence cascades, or judge-and-escalate routing;
- use deterministic code, SQL, regex, embeddings, or classic ML for classification and aggregation;
- batch independent tasks; parallelize only when extra calls do not increase total tokens unnecessarily;
- cap tool calls, iterations, retries, and recursion depth;
- use early stopping and stop sequences;
- use speculative decoding, quantization, pruning, distillation, or smaller self-hosted models for inference efficiency;
- fine-tune a smaller model for a stable repeated task;
- reserve high reasoning effort for tasks that benefit from it.

Compare effective cost per successful task. A cheap model that retries twice or produces a bad patch can cost more than one strong call.

## 10. Budgeting, observability, and evaluation

- count tokens before and after each transformation;
- record input, cached input, output, reasoning, tool, retry, and failure tokens;
- set per-request, per-user, per-task, and daily budgets;
- alert on context growth, cache-miss rate, retry loops, and output anomalies;
- maintain a representative eval set and compare quality/cost Pareto curves;
- sample raw traces for audit; store redacted summaries for routine dashboards;
- track cost per successful outcome and time-to-useful-result.

## Decision matrix

| Symptom | First lever | Next lever | Main risk |
|---|---|---|---|
| Assistant too chatty | output style + cap | structured output | omitted nuance |
| Terminal floods context | deterministic filter | command-specific projection | hidden failure |
| Long repeated system prompt | prefix/context cache | prompt refactor | cache misses/privacy |
| Old conversation dominates | state + summary | compaction | lost edge case |
| Huge repository task | targeted search/ranges | symbol index | missed dependency |
| RAG prompt too large | filter/rerank/dedupe | semantic compression | lower recall |
| Tool list too large | lazy tool discovery | schema compression | invalid/unsafe calls |
| Every task uses flagship | routing/cascade | fine-tuned small model | quality regression |
| Repeated identical jobs | response/result cache | batch | stale result |
| Unknown spend | instrumentation + budget | policy gateway | measurement overhead |

## Recommended rollout

1. Measure current token and task-success baselines.
2. Add terse output policy and hard output/tool-call caps.
3. Add deterministic shell/file filters with raw-output escape hatches.
4. Remove stale context and stabilize cache prefixes.
5. Add retrieval selection and tool lazy loading.
6. Add routing, batching, semantic compression, or model changes only with evals.

