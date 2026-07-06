FROM ghcr.io/laude-institute/t-bench/python-3-13:20250620

RUN apt-get update && apt-get install -y \
    postgresql \
    postgresql-contrib \
    && rm -rf /var/lib/apt/lists/*

RUN pip install pyyaml==6.0.2 psycopg2-binary==2.9.10
RUN pip install pytest==8.4.2 psutil==6.1.1

COPY py-opt-bench /app/py-opt-bench

WORKDIR /app
