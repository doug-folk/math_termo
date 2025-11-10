# Image para executar as análises do Termo com Python 3.12
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Gera wordlist normalizada durante o build para evitar passo adicional
RUN python scripts/prepare_data.py

CMD ["bash"]
