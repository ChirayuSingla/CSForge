FROM python:3.12-slim-bookworm
COPY execution/runner.py /opt/csforge/runner.py
WORKDIR /workspace
ENTRYPOINT ["python3", "/opt/csforge/runner.py"]
