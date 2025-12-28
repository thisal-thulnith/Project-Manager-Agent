FROM python:3.13-slim

WORKDIR /pm 


COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip uninstall -y psycopg2 psycopg2-binary || true && \
    pip install --no-cache-dir --force-reinstall psycopg2-binary==2.9.10 && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "main.py"]
