FROM python:3.12-alpine@sha256:bc21b0346f531d55bcf3759f1f03df668fa0f0ba6bb1f5fa50f395f9dd680ea7

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MALLOC_ARENA_MAX=2

RUN apk add --no-cache ca-certificates tzdata \
    && mkdir -p /data \
    && chown 1000:1000 /data

WORKDIR /app
COPY schedule_sync.py /app/schedule_sync.py
USER 1000:1000

ENTRYPOINT ["python", "-I", "/app/schedule_sync.py"]
