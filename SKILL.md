---
name: token-optimization
description: Reduce avoidable LLM token and inference cost without sacrificing correctness or safety. Use for terse/caveman output, long sessions, noisy command output, oversized context/tools, caching, compression, model routing, or token budgets.
---

# Token optimization

Optimize the full path: request → context → tools → model/effort → output → retries → measurement.

## On activation

1. Find the costly surface: visible output, input context, tool output, repeated prefix, retrieval, reasoning, retries, or model choice.
2. Preserve the task contract: facts, constraints, code, paths, identifiers, errors, required fields, citations, and safety.
3. Start with the lowest-risk lever: deterministic selection/filtering, then caching/compaction, then lossy compression or model changes.
4. For one-off work, avoid measurement overhead. For repeated/high-volume work, compare cost per successful task and quality on representative runs.

## Profiles

Default to `balanced`; change only when asked or the task clearly warrants it.

- `lite`: normal prose; remove greetings, restatement, narration, repetition, and unsolicited next steps.
- `balanced`: concise prose; retain evidence, decisions, errors, commands, paths, caveats, and verification.
- `ultra`: terse labels/bullets for routine, low-ambiguity work; return to `balanced` if risk or ambiguity rises.
- `diagnostic`: retain more raw evidence while removing obvious noise; use for debugging and detailed reviews.

Accept `low-token mode`, `caveman mode`, `be terse`, or `$token-optimization in <profile>`. Do not promise a savings percentage without a measured baseline.

## Output and context

- Lead with the result. Omit greetings, praise, play-by-play, duplicate conclusions, and unrequested offers.
- Prefer compact prose, exact fields, paths, commands, and short evidence; do not abbreviate away meaning.
- Do not imply terse visible text reduces hidden reasoning tokens. Measure usage categories separately when available.
- Search before reading; load only relevant files/ranges. Exclude generated files, dependencies, binaries, and stale results unless needed.
- Deduplicate instructions/evidence. Replace completed branches with state: decisions, constraints, unresolved items, changed files, and source pointers. Rehydrate evidence for risky decisions.
- Keep stable prefixes stable for cache reuse. Apply output caps, stop sequences, schema outputs, verbosity, or reasoning-effort controls only where the current product/model actually supports them; caps can truncate correct work.

## Tools, commands, and retrieval

- Prefer narrow fields, pagination, quiet/porcelain modes, and deterministic filtering to an LLM summarizing raw output.
- Lazy-load tools. Shorten schemas only while retaining authorization, side effects, required arguments, units, defaults, and failure modes.
- Preserve command failures and an escape hatch to raw output. The included filter redacts only common secret formats; it is not DLP.
- For RAG: metadata filter → retrieve → rerank → deduplicate → select evidence; preserve source IDs and evaluate recall/citation correctness.
- Use lossy prompt compression (e.g. LLMLingua-family) only for large contexts with task-specific evaluation; preprocessing and information loss can outweigh savings.

## Caching, models, and measurement

- Cache repeated prefixes/results only with correct invalidation, tenant isolation, and privacy controls. Caching may lower billed/compute input without shrinking logical context.
- Route simple work to smaller/faster models and escalate on uncertainty or failed checks. Batch independent offline tasks when latency allows.
- Compare correctness/task success, input/cached/output/reasoning tokens, latency, calls, retries, failures, privacy, and cost per successful task. A cheap model that needs retries may cost more.
- Keep budgets for output, tool calls, retries, recursion, and fan-out; do not trade away required verification.

## Command-output filter

Resolve `<skill-dir>` to this skill's installed directory. Prefer `--run` to preserve the child command's exit code and avoid shell interpretation:

```powershell
python "<skill-dir>\scripts\filter_output.py" --profile balanced --dedupe --run git status --short
```

```bash
python "<skill-dir>/scripts/filter_output.py" --profile balanced --dedupe --run git status --short
```

For an existing pipeline, send text on stdin; note that a shell pipeline may mask the producer's exit code. Profiles: `lite`, `balanced`, `ultra`, `diagnostic`; `compact` remains a legacy alias. Limits include the omission marker and optional summary. ANSI/blank lines are removed, consecutive duplicates can be collapsed, important lines get priority, and common secret formats are redacted by default. Re-run raw when exact output matters. `--no-redact` disables redaction; only do so when safe.

Run regression tests after changing the filter:

```powershell
python -B -m unittest discover -s "<skill-dir>\tests" -v
```

## Safety and clarity override

Use clear normal prose for privacy/security warnings, destructive-action confirmation, legal/medical/financial caveats, user confusion, ambiguous instructions, and byte-exact diffs, failures, commands, URLs, or schemas. Brevity never outranks correctness or safety.

## References (load only as needed)

- [catalog.md](references/catalog.md): taxonomy and decision matrix.
- [tools.md](references/tools.md): skills, filters, compressors, MCP/hook options and trade-offs.
- [providers.md](references/providers.md): provider-specific controls to re-check before use.
- [project-setup.md](references/project-setup.md): minimal, stack-aware project instructions.

