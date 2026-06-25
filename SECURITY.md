# Security Policy

## Reporting a vulnerability

This is a research/educational benchmark with no network service, so the attack
surface is small — but if you find a security issue (for example, unsafe handling
of a user-supplied dataset path, or a problem in the optional API tier), please
report it **privately**.

- Preferred: open a [GitHub private security advisory](https://github.com/Halo52418/zh-rag-eval/security/advisories/new).
  This keeps the report private and notifies the maintainer directly.

Please do **not** open a public issue for an undisclosed vulnerability. We aim to
acknowledge reports within a week.

## Scope notes

- The optional `api` tier sends your data to a third-party model provider you
  configure. Review your provider's data policy before using it.
- Datasets are plain JSONL loaded from disk; only run benchmarks on data you trust.
