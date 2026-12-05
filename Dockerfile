FROM python:3.13.5-slim
WORKDIR /app
COPY src ./src
COPY tests ./tests
COPY data ./data
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 65534:65534
CMD ["python", "-m", "src.cli", "demo"]
