FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/cache/huggingface \
    FASTEMBED_CACHE_PATH=/cache/huggingface/fastembed

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY mcp/requirements.txt /app/mcp/requirements.txt
RUN pip install --no-cache-dir -r /app/mcp/requirements.txt

COPY cli/ /app/cli/
COPY cdif-proposals/ /app/cdif-proposals/
COPY evaluation/ /app/evaluation/
COPY mcp/ /app/mcp/
COPY config.example.json /app/config.example.json

RUN mkdir -p /app/research /cache/huggingface /root/.cache/sci-cdif

EXPOSE 8080

CMD ["python3", "mcp/server.py", "--transport", "streamable-http", "--host", "0.0.0.0", "--port", "8080"]
