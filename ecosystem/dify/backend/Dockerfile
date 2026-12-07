FROM python:3.12.11-slim
WORKDIR /app
COPY backend/app.py backend/story_text.py /app/backend/
COPY data /app/data
ENV BRIDGE_HOST=0.0.0.0 BRIDGE_PORT=18003 PYTHONDONTWRITEBYTECODE=1
USER 65534:65534
CMD ["python","backend/app.py"]
