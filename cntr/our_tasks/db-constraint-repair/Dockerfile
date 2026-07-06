FROM ghcr.io/laude-institute/t-bench/python-3-13:20250620

RUN apt-get update && apt-get install -y sqlite3 && rm -rf /var/lib/apt/lists/*

RUN pip install pytest==8.4.2

COPY init_db.sql /tmp/init_db.sql
RUN sqlite3 /app/store.db < /tmp/init_db.sql && rm /tmp/init_db.sql
