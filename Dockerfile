FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt "psycopg[binary]>=3.1"
COPY . .
RUN SECRET_KEY=build-only python manage.py collectstatic --noinput
RUN useradd -m app && mkdir -p /data && chown -R app /app /data
USER app
ENV MEDIA_ROOT=/data/media DATABASE_URL=sqlite:////data/db.sqlite3
VOLUME /data
EXPOSE 8000
# One worker with threads: the model is loaded once and needs about 1 GB of memory.
CMD ["sh", "-c", "python manage.py migrate --noinput && (python manage.py get_model || true) && exec gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --workers ${WORKERS:-1} --threads 4 --timeout 120"]
