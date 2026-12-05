# Build from the repo root:  docker build -f pulse/Dockerfile -t pulse .
FROM python:3.12-slim
WORKDIR /app
COPY pulse/requirements.txt pulse/requirements.txt
RUN pip install --no-cache-dir -r pulse/requirements.txt
COPY pulse pulse
RUN useradd --create-home pulse
USER pulse
WORKDIR /data
ENV PYTHONPATH=/app PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "-m", "pulse"]
