FROM mcr.microsoft.com/playwright/python:v1.49.0-jammy
RUN apt-get update && apt-get install -y pandoc fonts-dejavu && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir flask gunicorn anthropic pyswisseph tzdata playwright==1.49.0
COPY . .
ENV DATA_DIR=/data PORT=8000
CMD gunicorn -w 1 --threads 8 -t 0 -b 0.0.0.0:$PORT app:app
