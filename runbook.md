# Runbook: Troubleshooting performance issues

## Summary from latest log analysis
- Total requests: 8
- Errors: 4 (50.00%)
- Average latency: 0.00 ms
- Slowest request: 0 ms

## Detected error patterns and advice

- DB_TIMEOUT: 2 times
  -> Check database availability and network latency.
  -> Review query execution time; long queries may cause timeouts.

- DB_POOL_EXHAUSTED: 1 times
  -> Verify if the connection pool size is sufficient.
  -> Check for unclosed connections or excessive concurrent requests.

- OutOfMemoryError: 1 times
  -> Increase JVM/application heap size.
  -> Check for memory leaks using a profiler.
  -> Review caching strategy to avoid loading too much into memory.
