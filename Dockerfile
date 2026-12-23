FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["sh", "-c", "uvicorn backend.main:app --port 8000 & streamlit run frontend/app.py --server.port ${PORT:-8080} --server.address 0.0.0.0"]
