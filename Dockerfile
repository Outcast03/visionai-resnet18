FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    OMP_NUM_THREADS=1 \
    HF_HOME=/opt/huggingface

COPY requirements.txt requirements-api.txt ./

# Для распознавания достаточно процессора, библиотеки CUDA не нужны.
RUN pip install --no-cache-dir torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

# Включаем веса в образ, чтобы при запуске не зависеть от сети.
RUN python -c "import app.model"
ENV HF_HUB_OFFLINE=1

EXPOSE 8080
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
