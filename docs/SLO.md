# Service levels and operational response

These are targets, not an assertion that this short demonstration has achieved a production SLO.

## What is measured

The service emits one JSON `http_request` event after each HTTP request, including UTC timestamp,
server-generated request ID, HTTP method, matched route template, status code and elapsed milliseconds.
It never includes request bodies, authorization headers, query strings or concrete greeting names.
The local and Lambda adapters use the same middleware. `/healthz` is process liveness only.

The rolling window is 30 days. Eligible requests are `/hits` and `/hello/{name}`; exclude client 4xx,
health checks and unknown routes. Availability = eligible responses below 500 / all eligible responses.
Target: >=99.0%. Server-side p95 response duration target: <=500 ms (nearest-rank percentile).
This measures application handling, not client network latency. Lambda invocation errors and throttles
remain separate infrastructure indicators: a handled HTTP 503 is not necessarily a Lambda `Errors` metric.

The error budget is 1% of eligible requests: 100 failures at 10,000 requests. If failures in the last
seven days exceed half of that 30-day budget, pause feature releases and investigate. Restore service
through a reviewed plan or a verified previous release; never repair by disabling the security gates.
Low traffic makes percentage targets noisy. Require at least 100 requests and a complete window before
reporting compliance. Small demos are labelled `insufficient_data` even when every request succeeds.

## Query and reproduce

CloudWatch Logs Insights (application JSON only):

```text
fields timestamp, request_id, route, status_code, duration_ms
| filter event = "http_request" and status_code >= 500
| sort @timestamp desc
| limit 20
```

```text
filter event = "http_request" and route in ["/hits", "/hello/{name}"]
  and (status_code < 400 or status_code >= 500)
| stats count(*) as requests, sum(status_code >= 500) as failures,
        pct(duration_ms, 95) as p95_ms by bin(1h)
```

Export application events to private JSONL and run `python scripts/slo_report.py events.jsonl`.
It also accepts JSONL objects with a CloudWatch `message` field containing the application JSON.
Only pass `--complete-window` after verifying the export contains the complete rolling window.
The report contains aggregate numbers, not request data. Preserve raw logs privately with a short retention.

CloudWatch Errors/Throttles alarms use >=1 event in five minutes for the demonstration. They are not
production burn-rate alerts. Email delivery is a separate acceptance check from an alarm entering ALARM.
Reserved concurrency bounds simultaneous executions. Budget notifications can arrive after usage accrues.
