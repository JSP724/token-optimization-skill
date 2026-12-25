# Token Optimization Skill

A Codex skill for reducing avoidable token and inference cost while preserving correctness, safety, and user requirements.

The skill provides guidance for concise responses, efficient context and tool use, command-output filtering, project setup, and provider-specific workflows. See `SKILL.md` for the entry point and `references/` for supporting material.

## Sharing output

`scripts/codex_usage.py` replaces session, parent session and turn identifiers with labels after deduplication. Labels preserve links within one JSON report and start over on the next run. Keep source logs private.

`scripts/filter_output.py` masks some common secret formats by default. It cannot guarantee removal of credentials, personal data or other sensitive content. Review output before sharing it. The `--no-redact` option disables masking.
