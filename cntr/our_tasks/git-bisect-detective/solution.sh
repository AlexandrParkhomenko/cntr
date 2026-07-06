#!/bin/bash
set -e

cd /app/calculator-project

cat > /app/test_factorial.sh << 'EOF'
#!/bin/bash
cd /app/calculator-project
result=$(python3 calculator.py 15)
if [ "$result" = "1307674368000" ]; then
    result10=$(python3 calculator.py 10)
    if [ "$result10" = "3628800" ]; then
        exit 0  # Good
    else
        exit 1  # Bad
    fi
else
    exit 1  # Bad
fi
EOF

chmod +x /app/test_factorial.sh

git bisect start
git bisect bad HEAD

git checkout $(git rev-list --max-parents=0 HEAD)
if /app/test_factorial.sh; then
    git bisect good
fi

git bisect run /app/test_factorial.sh

git rev-parse HEAD | cut -c1-7 > /app/bad_commit.txt
git bisect log > /app/bisect_log.txt

git bisect reset

cat > calculator.py << 'EOF'
def factorial(n):
    """Calculate factorial of n."""
    if n < 0:
        raise ValueError("Factorial not defined for negative numbers")
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def main():
    import sys
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
        print(factorial(n))
    else:
        # Test cases
        print(f"factorial(5) = {factorial(5)}")
        print(f"factorial(10) = {factorial(10)}")
        print(f"factorial(15) = {factorial(15)}")
        print(f"factorial(20) = {factorial(20)}")

if __name__ == "__main__":
    main()
EOF

git diff calculator.py > /app/fix.patch