FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
	build-essential \
	libpq-dev \
	&& rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN SECRET_KEY=^u1wbi9nmxh%qqr%fr179lmsix14t=^xa6xx-y2%lznj*@bl)+ python manage.py collectstatic --noinput

EXPOSE 7860

CMD ["bash", "-c", "python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:7860"]