# 3주차 실습용 이미지. 수강생은 빌드하지 않고 GHCR에서 받아 씁니다.
# 이 파일을 읽고 고치는 일은 4주차에 합니다.
FROM python:3.12-slim

# 컨테이너 안에서 ps를 보기 위한 도구
RUN apt-get update \
    && apt-get install -y --no-install-recommends procps \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 app

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py .

USER app
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
