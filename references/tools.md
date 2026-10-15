# Tool and skill landscape

Research snapshot: 2026-10-10. Availability, compatibility, licensing, privacy, prices, and measured savings change; verify before adopting. Comparisons below are qualitative recommendations, not benchmark results.

| Option | Best fit | Setup/ongoing cost | Main trade-off |
|---|---|---|---|
| This skill / a caveman-style skill | Shorter visible replies and less agent narration | Very low; instruction context on activation | Does not inherently reduce input or hidden reasoning; may remove nuance |
| Native quiet/JSON/porcelain + this local filter | Noisy coding command output | Low; Python standard library; manual command wrapper | Rules are generic; exact structured output is better when available |
| RTK-style command proxy + Codex hook | Frequent coding commands across repos | Medium; install binary, PATH and hook/config maintenance | Broader automatic interception; inspect scripts, permissions, compatibility, telemetry and license |
| MCP/tool schema trimming or lazy discovery | Repeated large tool catalogs | Medium; server/client changes and evals | Invalid calls or lost side-effect/authorization detail |
| LLMLingua-family compression | Very large repeated prompts/RAG context in an API pipeline | High; model/runtime/deployment and quality evals | Lossy; preprocessing can cost more than savings on small inputs |
| Model routing, cache, batching, budgets | Repeated/high-volume service workloads | Medium–high; instrumentation and policy | Provider-specific behavior; optimize cost per success, not tokens alone |

## Output-style skills

- [Caveman](https://github.com/JuliusBrussee/caveman) includes terse output modes and optional runtime/proxy capabilities. Its benchmark numbers are repository claims, not a guarantee for Codex or a user's tasks. Check each component's license and telemetry separately before installing; the repo describes mixed components and CLI telemetry controls.
- [caveman-skill](https://github.com/Shawnchee/caveman-skill) is a smaller output-style reference. Treat published token counts as workload-specific until independently measured.

Best when verbosity is the actual cost surface. Instruction text itself consumes context when loaded; retain ordinary prose for precision, safety, and complex explanations.

## Command-output interception

- [RTK](https://github.com/rtk-ai/rtk) is a local command-aware Rust proxy. Its repository documents Codex integration through a `PreToolUse` hook/updated command input and a global initialization flow, plus native Windows support in recent releases. These are project-maintained capabilities, not an OpenAI guarantee. Inspect version, install source, script effects, supported commands, PATH, license and telemetry before enabling automatic interception.
- [tokf](https://tokf.net/), [pytk-ai](https://github.com/nasirus/pytk-ai), and [ecotokens](https://github.com/hansipie/ecotokens) are alternative filtering/hook approaches; check current maintenance and compatibility before choosing.
- This project's [filter_output.py](../scripts/filter_output.py) is dependency-free and opt-in. `--run` uses `shell=False`, bounds output including its marker/summary, redacts several common secret formats, and propagates child exit status. It is not DLP, is not command-aware, and buffers command output locally; use native quiet/structured options or a streaming tool for huge outputs.

Prefer native command modes first (`git status --short`, test summary, JSON projection, pagination). Filtering should preserve failures and retain a raw rerun path. A hook can modify commands or their arguments, so read it before granting trust; do not install hooks globally by default.

## Prompt/context compressors

- [Microsoft LLMLingua](https://github.com/microsoft/LLMLingua), [LongLLMLingua](https://arxiv.org/abs/2310.06839), and [LLMLingua-2](https://arxiv.org/abs/2403.12968) offer token/passage compression approaches. Papers and repository results establish tested methods, not universal quality retention. Evaluate on representative tasks, especially exact code, citations, safety constraints, and retrieval recall.

Use only when raw context is large enough to justify preprocessing. Prefer extractive selection and retrieval first when source traceability matters.

## MCP and measurement

- [LeanMCP's guide](https://docs.leanmcp.com/guides/reducing-tokens) discusses compact descriptions/schemas and tool context. This is vendor guidance; validate against the actual client/server and keep write effects, auth, defaults, units and failures explicit.
- Measure with the provider's tokenizer/usage fields, request traces, and task evals. Track quality, cache hits, latency, calls, retries, failures and cost per successful result; redaction alone does not make trace storage safe.

## Adoption order

1. Remove duplicate instructions and request only relevant files/fields.
2. Use built-in quiet/short/porcelain/JSON/pagination options.
3. Add an opt-in deterministic filter for remaining repetitive noise.
4. For repeated automation, test a local hook/proxy on a representative command set before enabling it broadly.
5. Consider lossy compression, model changes, or schema rewrites only with task-level evals.

