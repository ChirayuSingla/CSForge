FROM mcr.microsoft.com/dotnet/sdk:8.0-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
COPY execution/runner.py /opt/csforge/runner.py
WORKDIR /workspace
ENTRYPOINT ["python3", "/opt/csforge/runner.py"]
