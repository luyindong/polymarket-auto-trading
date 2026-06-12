FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /app/data /app/logs
EXPOSE 8080
CMD ["python", "main.py", "run", "--web", "--port", "8080"]
