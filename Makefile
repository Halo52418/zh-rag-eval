.PHONY: install bench compare test lint readme-sync demo clean

install:  ## install the package with dev tooling
	pip install -e ".[dev]"

bench:  ## run the canonical (accessible-tier) benchmark -> results/results.csv
	rm -f results/results.csv
	python -m zh_rag_eval.run

compare:  ## run the config sweep -> results/comparison.csv
	rm -f results/comparison.csv
	python -m zh_rag_eval.run --output results/comparison.csv --tag accessible
	python -m zh_rag_eval.run --output results/comparison.csv --rerank overlap --tag rerank-overlap
	python -m zh_rag_eval.run --output results/comparison.csv --top-k 1 --tag topk1-context

test:  ## run the test suite
	python -m pytest

lint:  ## lint with ruff
	ruff check .

readme-sync:  ## fail if README.md and README.zh-CN.md drift apart
	python scripts/check_readme_sync.py

demo:  ## print a single benchmark run to the terminal (for the demo GIF)
	python -m zh_rag_eval.run

clean:  ## remove caches and generated csv
	rm -rf .pytest_cache .ruff_cache src/*.egg-info
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
