FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py engine.py example.json ./
COPY templates/ templates/
USER 10001
EXPOSE 8101
CMD ["gunicorn","--bind","0.0.0.0:8101","--timeout","60","app:app"]
