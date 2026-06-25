# zh_qa — seed Chinese QA evaluation set

A small, hand-authored Chinese question-answering set used as the default
benchmark for `zh-rag-eval`. It is intentionally tiny so the whole benchmark runs
in seconds with no downloads; it is meant to be **extended**, not treated as a
definitive leaderboard.

## Files

| File | One line per | Schema |
| --- | --- | --- |
| `corpus.jsonl` | document | `{"id", "title", "text"}` |
| `questions.jsonl` | question | `{"id", "question", "answer", "gold_doc_ids", "answer_aliases"?}` |

- `gold_doc_ids` lists the document(s) that genuinely support the answer.
- Each `answer` is a **verbatim span** of its gold document, so the model-free
  extractive baseline can be scored with an exact-substring `answer_hit`.

## Provenance & license

- **Authored from scratch** for this repository. The passages paraphrase
  widely-known, uncontroversial facts (capitals, basic physics constants,
  well-known history) in the authors' own words; no text was copied from any
  source corpus.
- Released under **CC0-1.0** (public domain dedication) so it can be freely
  reused and extended. This is separate from the repository's Apache-2.0 code
  license.

## Contributing data

See [`../../CONTRIBUTING.md`](../../CONTRIBUTING.md). New items must keep the
verbatim-span invariant for `answer` and cite a clear provenance/license for any
text that is not authored from scratch.
