"""Tests to verify the py-opt-bench system is running correctly."""
import json
import subprocess
from pathlib import Path
import psutil


def test_postgresql_is_running():
    """Test that PostgreSQL is running on port 5432."""
    postgres_running = False
    for proc in psutil.process_iter(['name', 'cmdline']):
        try:
            if proc.info['name'] == 'postgres' or (
                proc.info['cmdline'] and 'postgres' in ' '.join(proc.info['cmdline'])
            ):
                postgres_running = True
                break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    assert postgres_running, "PostgreSQL is not running"


def test_pgdata_directory_exists():
    """Test that the PostgreSQL data directory exists with correct permissions."""
    pgdata = Path("/app/pgdata")
    assert pgdata.exists(), f"PostgreSQL data directory {pgdata} does not exist"
    assert pgdata.is_dir(), f"{pgdata} is not a directory"

    # Check permissions (should be 700)
    stat = pgdata.stat()
    perms = oct(stat.st_mode)[-3:]
    assert perms == "700", f"pgdata permissions are {perms}, expected 700"


def test_config_file_exists():
    """Test that the config.yaml file exists."""
    config_path = Path("/app/py-opt-bench/config.yaml")
    assert config_path.exists(), f"Configuration file {config_path} does not exist"


def test_config_has_correct_db_uri():
    """Test that config.yaml has the correct database URI."""
    import yaml

    config_path = Path("/app/py-opt-bench/config.yaml")
    with open(config_path) as f:
        config = yaml.safe_load(f)

    expected_uri = "postgresql://benchuser:benchpass@localhost:5432/optbench"
    actual_uri = config.get("database", {}).get("uri", "")

    assert actual_uri == expected_uri, (
        f"Database URI in config is '{actual_uri}', expected '{expected_uri}'"
    )


def test_database_schema_exists():
    """Test that the database schema has been created via Alembic migrations."""
    import psycopg2

    try:
        conn = psycopg2.connect(
            "postgresql://benchuser:benchpass@localhost:5432/optbench"
        )
        cur = conn.cursor()

        # Check for products table
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = 'products'
            )
        """)
        products_exists = cur.fetchone()[0]
        assert products_exists, "products table does not exist"

        # Check for orders table
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = 'orders'
            )
        """)
        orders_exists = cur.fetchone()[0]
        assert orders_exists, "orders table does not exist"

        # Check that data was seeded
        cur.execute("SELECT COUNT(*) FROM products")
        product_count = cur.fetchone()[0]
        assert product_count > 0, "products table is empty"

        cur.execute("SELECT COUNT(*) FROM orders")
        order_count = cur.fetchone()[0]
        assert order_count > 0, "orders table is empty"

        cur.close()
        conn.close()
    except Exception as e:
        raise AssertionError(f"Database connection or schema check failed: {e}")


def test_benchmark_results_exist():
    """Test that the benchmark results JSON file exists."""
    results_path = Path("/app/benchmark_results.json")
    assert results_path.exists(), f"Benchmark results file {results_path} does not exist"


def test_benchmark_results_valid():
    """Test that the benchmark results are valid and show optimizations."""
    results_path = Path("/app/benchmark_results.json")

    with open(results_path) as f:
        results = json.load(f)

    # Check basic structure
    assert "runs" in results, "Results missing 'runs' field"
    assert "seed" in results, "Results missing 'seed' field"
    assert "modules" in results, "Results missing 'modules' field"

    # Check that runs and seed match expected values
    assert results["runs"] == 10, f"Expected 10 runs, got {results['runs']}"
    assert results["seed"] == 42, f"Expected seed 42, got {results['seed']}"

    # Check that at least 2 modules were tested
    modules = results["modules"]
    assert len(modules) >= 2, f"Expected at least 2 modules, got {len(modules)}"

    # Check that module names include our test modules
    module_names = {m["module"] for m in modules}
    expected_modules = {"slow_queries", "inefficient_loops"}
    assert expected_modules.issubset(module_names), (
        f"Expected modules {expected_modules}, got {module_names}"
    )

    # Check that at least one module shows optimization improvement
    faster_count = sum(1 for m in modules if m.get("faster_after_fix", False))
    assert faster_count >= 1, "No modules show optimization improvement"

    # Verify each module has required fields
    for module in modules:
        assert "module" in module, "Module missing 'module' field"
        assert "original" in module, "Module missing 'original' field"
        assert "optimized" in module, "Module missing 'optimized' field"
        assert "speedup" in module, "Module missing 'speedup' field"
        assert "faster_after_fix" in module, "Module missing 'faster_after_fix' field"

        # Check timing structure
        for timing_key in ["original", "optimized"]:
            timing = module[timing_key]
            assert "mean" in timing, f"{timing_key} timing missing 'mean'"
            assert "min" in timing, f"{timing_key} timing missing 'min'"
            assert "max" in timing, f"{timing_key} timing missing 'max'"
            assert "runs" in timing, f"{timing_key} timing missing 'runs'"
