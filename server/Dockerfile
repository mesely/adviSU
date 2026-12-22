# Stages: `dev` (tests and live reload, source mounted by docker-compose.dev.yml) and `runtime`
# (default: the image that is deployed).
FROM python:3.12-slim AS builder

# The CPU index keeps the image free of CUDA libraries on x86 machines.
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_EXTRA_INDEX_URL=https://download.pytorch.org/whl/cpu

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/* \
    && python -m venv /opt/venv

COPY server/requirements.txt /tmp/requirements.txt
RUN /opt/venv/bin/pip install --prefer-binary -r /tmp/requirements.txt


FROM builder AS dev

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TOKENIZERS_PARALLELISM=false

# Two tests ask Git which files are tracked; the mounted repository belongs to the host user.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    && git config --system --add safe.directory /workspace

COPY server/requirements-dev.txt /tmp/requirements-dev.txt
RUN pip install --prefer-binary -r /tmp/requirements-dev.txt

WORKDIR /workspace
EXPOSE 8000


FROM python:3.12-slim AS runtime

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/.cache/huggingface \
    TOKENIZERS_PARALLELISM=false \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    MALLOC_ARENA_MAX=2

RUN addgroup --system advisu \
    && adduser --system --ingroup advisu --home /app advisu

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY --chown=advisu:advisu server/ /app/
COPY --chown=advisu:advisu data/ /app/data/
COPY --chown=advisu:advisu server/docker-entrypoint.sh /usr/local/bin/advisu-entrypoint

RUN chmod 0755 /usr/local/bin/advisu-entrypoint \
    && mkdir -p /app/chroma_store /app/uploaded_documents /app/sources /app/.cache/huggingface /app/outputs/retrieval_cache \
    && python -m modules.index_snapshot /app/index_snapshot/bm25f.pkl \
    && chown -R advisu:advisu /app

# Prepared above; the server loads it at start-up instead of building the index in a question.
ENV ADVISU_INDEX_SNAPSHOT=/app/index_snapshot/bm25f.pkl

USER advisu

EXPOSE 8000 10000

HEALTHCHECK --interval=30s --timeout=5s --start-period=900s --retries=5 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/test' % os.getenv('PORT', '8000'), timeout=3)" || exit 1

ENTRYPOINT ["advisu-entrypoint"]
# Shell expansion is intentional: Render injects PORT (normally 10000), while
# docker compose leaves it at 8000 for local development.
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
