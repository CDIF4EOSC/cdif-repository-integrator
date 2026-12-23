FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/cache/huggingface

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY cli/ ./cli/
COPY tests/ ./tests/
COPY docs/ ./docs/
COPY README.md LICENSE ./

# Verify offline unit tests pass
RUN python3 -m unittest discover -s tests -v

ENTRYPOINT ["python3"]
CMD ["cli/cdif-explorer.py", "--help"]
