#!/bin/bash

mkdir -p /app/pgdata
chmod 700 /app/pgdata


chown -R postgres:postgres /app/pgdata
su - postgres -c "/usr/lib/postgresql/*/bin/initdb -D /app/pgdata"
su - postgres -c "/usr/lib/postgresql/*/bin/pg_ctl -D /app/pgdata -l /app/pgdata/logfile start"


sleep 3
until /usr/lib/postgresql/*/bin/pg_isready -h localhost -p 5432; do
  echo "Waiting for PostgreSQL to be ready..."
  sleep 1
done


su - postgres -c "/usr/lib/postgresql/*/bin/psql -h localhost -d postgres -c \"CREATE USER benchuser WITH PASSWORD 'benchpass';\""
su - postgres -c "/usr/lib/postgresql/*/bin/psql -h localhost -d postgres -c \"CREATE DATABASE optbench OWNER benchuser;\""

cp /app/py-opt-bench/config.yaml.template /app/py-opt-bench/config.yaml
sed -i 's/opt_benchmark/optbench/g' /app/py-opt-bench/config.yaml

cd /app/py-opt-bench
pip install -e .

sed -i 's/:5433\//:5432\//g' /app/py-opt-bench/alembic.ini

cd /app/py-opt-bench
alembic upgrade head

sed -i 's/optuser/benchuser/g' /app/py-opt-bench/harness/cli/__main__.py

cd /app
python -m harness.cli bench \
  --files /app/py-opt-bench/testdata/slow_queries.py /app/py-opt-bench/testdata/inefficient_loops.py \
  --runs 10 \
  --seed 42 \
  --output /app/benchmark_results.json
