FROM ghcr.io/laude-institute/t-bench/python-3-13:20250620

RUN apt-get update && \
    apt-get install -y git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN pip install pytest==8.4.2

WORKDIR /app

COPY setup_repo.py /app/setup_repo.py

RUN chmod +x /app/setup_repo.py && \
    python3 /app/setup_repo.py

RUN rm /app/setup_repo.py && rm -f /app/.bad_commit_hash