FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc python3 libc6-dev && rm -rf /var/lib/apt/lists/*
COPY execution/runner.py /opt/csforge/runner.py
WORKDIR /workspace
ENTRYPOINT ["python3", "/opt/csforge/runner.py"]
