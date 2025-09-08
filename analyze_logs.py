import sys
import re
from collections import Counter

# Predefined troubleshooting advice for common errors
TROUBLESHOOTING_GUIDE = {
    "DB_TIMEOUT": [
        "Check database availability and network latency.",
        "Review query execution time; long queries may cause timeouts."
    ],
    "DB_POOL_EXHAUSTED": [
        "Verify if the connection pool size is sufficient.",
        "Check for unclosed connections or excessive concurrent requests."
    ],
    "OutOfMemoryError": [
        "Increase JVM/application heap size.",
        "Check for memory leaks using a profiler.",
        "Review caching strategy to avoid loading too much into memory."
    ]
}

def parse_logs(file_path):
    total_requests = 0
    errors = []
    latencies = []

    # Regex to catch latency in ms (e.g., '3000 ms')
    latency_pattern = re.compile(r"(\d+)\s*ms")

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "INFO" in line or "ERROR" in line or "WARN" in line:
                total_requests += 1

            if "ERROR" in line:
                # Extract error keyword for categorization
                if "Timeout" in line or "timeout" in line:
                    errors.append("DB_TIMEOUT")
                elif "cannot acquire connection" in line or "Connection limit reached" in line:
                    errors.append("DB_POOL_EXHAUSTED")
                elif "OutOfMemoryError" in line:
                    errors.append("OutOfMemoryError")
                else:
                    errors.append("UNKNOWN_ERROR")

            match = latency_pattern.search(line)
            if match:
                latencies.append(int(match.group(1)))

    return total_requests, errors, latencies

def generate_summary(total_requests, errors, latencies):
    error_counts = Counter(errors)
    total_errors = sum(error_counts.values())
    error_rate = (total_errors / total_requests * 100) if total_requests > 0 else 0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    max_latency = max(latencies) if latencies else 0

    summary = []
    summary.append("==== Log Analysis Summary ====")
    summary.append(f"Total requests: {total_requests}")
    summary.append(f"Total errors: {total_errors} ({error_rate:.2f}%)")
    summary.append(f"Average latency: {avg_latency:.2f} ms")
    summary.append(f"Slowest request: {max_latency} ms\n")

    summary.append("Error messages:")
    for err, count in error_counts.items():
        summary.append(f"  {err}: {count} times")

    return "\n".join(summary), error_counts, avg_latency, max_latency

def generate_runbook(total_requests, total_errors, avg_latency, max_latency, error_counts):
    runbook = []
    runbook.append("# Runbook: Troubleshooting performance issues\n")

    runbook.append("## Summary from latest log analysis")
    runbook.append(f"- Total requests: {total_requests}")
    runbook.append(f"- Errors: {total_errors} ({(total_errors/total_requests*100):.2f}%)")
    runbook.append(f"- Average latency: {avg_latency:.2f} ms")
    runbook.append(f"- Slowest request: {max_latency} ms\n")

    runbook.append("## Detected error patterns and advice\n")
    for err, count in error_counts.items():
        runbook.append(f"- {err}: {count} times")
        if err in TROUBLESHOOTING_GUIDE:
            for tip in TROUBLESHOOTING_GUIDE[err]:
                runbook.append(f"  -> {tip}")
        else:
            runbook.append("  -> Investigate application-specific logs for details.")
        runbook.append("")

    return "\n".join(runbook)

def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_logs.py <logfile>")
        sys.exit(1)

    logfile = sys.argv[1]
    total_requests, errors, latencies = parse_logs(logfile)
    summary, error_counts, avg_latency, max_latency = generate_summary(total_requests, errors, latencies)

    print(summary)

    runbook_content = generate_runbook(total_requests, len(errors), avg_latency, max_latency, error_counts)

    # Write runbook to file safely with UTF-8 encoding
    with open("runbook.md", "w", encoding="utf-8") as f:
        f.write(runbook_content)

    print("\nRunbook generated: runbook.md")

if __name__ == "__main__":
    main()
