FROM python:3.11-slim-bookworm AS spark

RUN apt-get update \
    && apt-get install -y --no-install-recommends openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip install --no-cache-dir pyspark==4.0.2

WORKDIR /workspace
COPY etl/ etl/
COPY exercises/ exercises/
COPY data/ data/
COPY tests/ tests/

FROM spark AS notebook

RUN python -m pip install --no-cache-dir ipykernel==7.1.0
