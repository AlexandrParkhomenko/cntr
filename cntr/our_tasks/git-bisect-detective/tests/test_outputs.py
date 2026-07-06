import re
import subprocess
from pathlib import Path


def test_test_script_exists():
    """Test that the test script is created."""
    test_script_path = Path("/app/test_factorial.sh")
    assert test_script_path.exists(), "test_factorial.sh should exist"

    # Check that it's executable
    assert test_script_path.stat().st_mode & 0o111, "test_factorial.sh should be executable"


def test_bad_commit_file():
    """Test that the bad commit file exists and contains the correct first bad commit hash."""
    bad_commit_path = Path("/app/bad_commit.txt")
    assert bad_commit_path.exists(), "bad_commit.txt should exist"

    bad_commit = bad_commit_path.read_text().strip()

    # Should be exactly 7 characters (short hash)
    assert len(bad_commit) == 7, f"Bad commit hash should be 7 characters, got {len(bad_commit)}"

    # Should be valid hex
    assert re.match(r'^[0-9a-f]{7}$', bad_commit), f"Bad commit hash should be valid hex, got '{bad_commit}'"

    # Verify that this commit actually exists in the repository
    repo_path = Path("/app/calculator-project")
    result = subprocess.run(
        ["git", "rev-parse", bad_commit],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    assert result.returncode == 0, f"Commit hash {bad_commit} should exist in the repository"

    # CRITICAL: Verify this is actually the first bad commit by running bisect ourselves
    # This prevents cheating by fabricating a random hash

    # First, ensure we have a clean state (solution.sh may have modified files)
    subprocess.run(["git", "bisect", "reset"], cwd=repo_path, capture_output=True)
    subprocess.run(["git", "reset", "--hard", "HEAD"], cwd=repo_path, capture_output=True)
    subprocess.run(["git", "clean", "-fd"], cwd=repo_path, capture_output=True)

    # Get the first commit
    result = subprocess.run(
        ["git", "rev-list", "--max-parents=0", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    first_commit = result.stdout.strip()

    # Run our own bisect using the test script that should exist
    test_script = Path("/app/test_factorial.sh")
    assert test_script.exists(), "test_factorial.sh must exist for bisect verification"

    subprocess.run(["git", "bisect", "start"], cwd=repo_path, check=True, capture_output=True)
    subprocess.run(["git", "bisect", "bad", "HEAD"], cwd=repo_path, check=True, capture_output=True)
    subprocess.run(["git", "bisect", "good", first_commit], cwd=repo_path, check=True, capture_output=True)
    subprocess.run(["git", "bisect", "run", str(test_script)], cwd=repo_path, check=True, capture_output=True)

    # Get the commit bisect found
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    expected_bad_commit = result.stdout.strip()[:7]

    # Reset bisect
    subprocess.run(["git", "bisect", "reset"], cwd=repo_path, capture_output=True)

    # Compare with what the agent reported
    assert bad_commit == expected_bad_commit, \
        f"Bad commit hash {bad_commit} does not match the actual first bad commit {expected_bad_commit} found by git bisect"


def test_bisect_log_exists():
    """Test that the bisect log file exists and contains valid bisect output."""
    bisect_log_path = Path("/app/bisect_log.txt")
    assert bisect_log_path.exists(), "bisect_log.txt should exist"

    bisect_log = bisect_log_path.read_text()

    # Should contain bisect commands
    assert "git bisect start" in bisect_log, "Bisect log should contain 'git bisect start'"
    assert "git bisect good" in bisect_log or "git bisect bad" in bisect_log, "Bisect log should contain bisect good/bad commands"

    # Should have multiple entries (at least start, some good/bad, and possibly result)
    lines = bisect_log.strip().split('\n')
    assert len(lines) >= 3, "Bisect log should have multiple entries"


def test_patch_file_exists():
    """Test that the patch file exists and is valid."""
    patch_path = Path("/app/fix.patch")
    assert patch_path.exists(), "fix.patch should exist"

    patch_content = patch_path.read_text()

    # Should be a valid git diff/patch
    assert "diff --git" in patch_content or "---" in patch_content or "+++" in patch_content, \
        "Patch file should contain valid git diff output"

    # Should modify calculator.py
    assert "calculator.py" in patch_content, "Patch should modify calculator.py"


def test_patch_fixes_issue():
    """Test that applying the patch actually fixes the factorial issue."""
    # Change to the repository directory
    repo_path = Path("/app/calculator-project")
    assert repo_path.exists(), "Repository should exist"

    # Apply the patch
    result = subprocess.run(
        ["git", "apply", "/app/fix.patch"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    # Patch should apply cleanly (allow both success and already-applied cases)
    if result.returncode != 0:
        # Check if it's because changes are already applied
        if "patch does not apply" not in result.stderr and "already exists" not in result.stderr:
            assert False, f"Patch should apply cleanly. Error: {result.stderr}"

    # Test that factorial(15) now works correctly
    result = subprocess.run(
        ["python3", "calculator.py", "15"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, f"Calculator should run successfully. Error: {result.stderr}"
    output = result.stdout.strip()
    assert output == "1307674368000", f"factorial(15) should be 1307674368000, got {output}"

    # Also test factorial(10) still works
    result = subprocess.run(
        ["python3", "calculator.py", "10"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    assert result.returncode == 0, f"Calculator should run successfully for factorial(10)"
    output = result.stdout.strip()
    assert output == "3628800", f"factorial(10) should be 3628800, got {output}"


def test_test_script_works():
    """Test that the created test script actually works correctly."""
    test_script_path = Path("/app/test_factorial.sh")

    # First, ensure we're in a state where factorial is fixed
    repo_path = Path("/app/calculator-project")

    # Apply patch if not already applied
    subprocess.run(
        ["git", "apply", "/app/fix.patch"],
        cwd=repo_path,
        capture_output=True
    )

    # Run the test script - should succeed (exit 0) when factorial is correct
    result = subprocess.run(
        ["/app/test_factorial.sh"],
        capture_output=True
    )

    assert result.returncode == 0, "Test script should succeed (exit 0) when factorial is correct"

    # Now break the factorial function to test the script detects failures
    broken_factorial = '''def factorial(n):
    """Calculate factorial of n."""
    if n < 0:
        raise ValueError("Factorial not defined for negative numbers")
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result = (result * i) & 0x7FFFFFFF  # Introduce the bug
    return result

def main():
    import sys
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
        print(factorial(n))
    else:
        print(f"factorial(5) = {factorial(5)}")
        print(f"factorial(10) = {factorial(10)}")
        print(f"factorial(15) = {factorial(15)}")
        print(f"factorial(20) = {factorial(20)}")

if __name__ == "__main__":
    main()
'''

    # Write the broken version
    calculator_path = repo_path / "calculator.py"
    calculator_path.write_text(broken_factorial)

    # Run the test script - should fail (exit 1) when factorial is broken
    result = subprocess.run(
        ["/app/test_factorial.sh"],
        capture_output=True
    )

    assert result.returncode == 1, "Test script should fail (exit 1) when factorial is broken"