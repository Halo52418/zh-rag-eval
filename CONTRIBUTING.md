# Contributing to zh-rag-eval

Thanks for your interest! A quick, honest note on scope first, because it shapes
what gets merged.

## Project scope

zh-rag-eval optimizes for **pedagogical clarity** and **benchmark integrity**, not
feature breadth. The whole value of the repo is that it is small enough to read in
one sitting and that every number is reproducible. That means:

- Changes that make the code clearer, the metrics more honest, or the dataset
  better-documented are very welcome.
- Large framework integrations, heavyweight dependencies in the core, or features
  that only work behind an API key / GPU generally belong in an **optional extra**
  or a fork. Please open an issue before a big PR — it's not personal, it's to keep
  the core walkable.

## Development setup

```bash
pip install -e ".[dev]"
make test          # pytest
make lint          # ruff
make readme-sync   # both READMEs must stay structurally in sync
make bench         # regenerate results/results.csv
```

CI runs lint + README sync + tests on Python 3.9 / 3.11 / 3.12, and smoke-runs the
benchmark. Please make sure all four pass locally.

## Contributing data

The default benchmark lives in [`data/zh_qa/`](data/zh_qa/). New entries must:

1. Keep each `answer` a **verbatim span** of its gold document (so the model-free
   `answer_hit` is well-defined).
2. List the genuinely-supporting document(s) in `gold_doc_ids`.
3. Cite a clear **provenance and license** for any text not authored from scratch.
   Do not paste copyrighted passages.

If you change the data or a metric, update
[`docs/how-it-was-measured.md`](docs/how-it-was-measured.md) and re-run
`make bench` / `make compare` so the committed results stay accurate.

## Commits & authorship

Small, descriptive commits are preferred over one giant squash. Write your own
commit messages. By contributing you agree your contribution is licensed under the
repository's Apache-2.0 license.
