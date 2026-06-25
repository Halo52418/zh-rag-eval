FROM python:3.11-slim

WORKDIR /app
COPY . .

# Core install pulls zero runtime dependencies — the image stays tiny and the
# benchmark runs offline.
RUN pip install --no-cache-dir -e .

CMD ["python", "-m", "zh_rag_eval.run"]
