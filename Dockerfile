FROM python:3.11-slim
WORKDIR quickpoll/app
COPY app/requirements.txt .
RUN pip install -r requirements.txt
COPY app/ .
ENV APP_VERSION=1.0.0
EXPOSE 5000
CMD ["gunicorn", "--workers=2", "--bind=0.0.0.0:5000", "--access-logfile=-", "app:app"]

