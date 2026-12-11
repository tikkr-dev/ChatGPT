FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers \
    HOME=/config \
    CHATGPTWEB_HEADLESS=true \
    CHATGPTWEB_LOCAL_JS=true \
    CHATGPTWEB_REMOTE_INPUT_ENABLED=false

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY ChatGPTWeb ./ChatGPTWeb
RUN pip install --no-cache-dir '.[mcp]' \
    && playwright_firefox install --with-deps firefox \
    && chmod -R a+rX /opt/pw-browsers \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 99 --gid 100 --home-dir /config --no-create-home --shell /usr/sbin/nologin chatgptweb \
    && install -d -m 0700 -o 99 -g 100 /config

COPY deploy/unraid/start-chatgptweb /usr/local/bin/start-chatgptweb
RUN chmod 0755 /usr/local/bin/start-chatgptweb

WORKDIR /config
USER 99:100
VOLUME ["/config"]
EXPOSE 8000 8765
ENTRYPOINT ["/usr/local/bin/start-chatgptweb"]
