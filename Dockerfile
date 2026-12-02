FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /uvx /bin/

# The packages live outside /workspace, so mounting your folder there keeps them.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv PYTHONUNBUFFERED=1 PATH="/opt/venv/bin:$PATH"

WORKDIR /workspace
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

RUN useradd --create-home --uid 1000 student
USER student

EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--IdentityProvider.token="]
