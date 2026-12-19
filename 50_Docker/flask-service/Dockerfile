FROM python:3.12-slim-bookworm AS build
WORKDIR /src
COPY requirements.txt .
RUN pip wheel --no-cache-dir -w /wheels -r requirements.txt
COPY . .
RUN pip wheel --no-cache-dir --no-deps -w /wheels . && \
    pip install --no-index --find-links=/wheels course-customer-api && \
    pip install --no-cache-dir pytest==9.2.0 && \
    cd /tmp && python -m pytest --import-mode=importlib -q /src/test_app.py

FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN --mount=type=bind,from=build,source=/wheels,target=/wheels \
    pip install --no-cache-dir --no-index --find-links=/wheels course-customer-api
WORKDIR /srv
USER 10001:10001
EXPOSE 8000
CMD ["gunicorn", "--bind=0.0.0.0:8000", "--workers=2", "--timeout=30", "--graceful-timeout=25", "--access-logfile=-", "--access-logformat=%(m)s %(U)s %(s)s %(L)s", "app:create_app()"]
