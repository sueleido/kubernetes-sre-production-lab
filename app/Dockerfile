FROM python:3.12-slim

RUN useradd --create-home --shell /bin/false appuser
WORKDIR /app
COPY server.py .

USER appuser
EXPOSE 8080

CMD ["python3", "server.py"]
