FROM python:3.11-slim@sha256:8798bf1a196eecba5595914619d8544c21e7845f14e3ca893b8004f29631cb7f

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/pallets/click.git /workspace \
    && cd /workspace \
    && git checkout cf19179e8e2fd54c601378cec9e0d21bb12b6fb1 \
    && git remote remove origin \
    && git tag -d $(git tag -l) \
    && pip install --no-cache-dir -e . pytest==9.2.0

WORKDIR /workspace
