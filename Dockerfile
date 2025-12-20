FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_SYSTEM_PYTHON=1

# system deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:$PATH"

# copy dependency files first (for Docker cache)
COPY pyproject.toml uv.lock* ./

# install dependencies
RUN uv sync --frozen --no-dev

# copy project
COPY . .

RUN chmod +x /app/entrypoint.sh

EXPOSE 8010
ENTRYPOINT ["/app/entrypoint.sh"]
