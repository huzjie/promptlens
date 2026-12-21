FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY promptlens/ ./promptlens/
COPY configs/ ./configs/
COPY corpora/ ./corpora/
COPY examples/ ./examples/
COPY tools/ ./tools/
COPY scripts/ ./scripts/
COPY pyproject.toml README.md ./
RUN mkdir -p reports
EXPOSE 8765
CMD ["python", "-m", "promptlens", "serve", "--host", "0.0.0.0", "--port", "8765", "--reports-dir", "reports"]
