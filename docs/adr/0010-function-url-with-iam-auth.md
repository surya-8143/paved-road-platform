# 0010. Serve the Lambda through a Function URL with AWS_IAM authentication

- Status: Accepted
- Date: 2026-12-11 (records a choice implemented in the service module and verified in AWS on 2026-11-21, 2026-11-29 and 2026-12-05)

## Context

The demo service needs an HTTPS entry point on a personal Free Plan account. Every additional resource type must be bounded by the plan policy. Anonymous callers could use up reserved concurrency and credits ([threat model](../THREAT_MODEL.md)).

## Decision

`modules/serverless-service` creates one `aws_lambda_function_url` with `authorization_type = "AWS_IAM"` and `invoke_mode = "BUFFERED"` in front of the function. The service is not put behind API Gateway. `policy/plan.rego` lists the approved resource types, and no API Gateway type is on that list, so a plan that adds one is denied.

A public URL (`public_url = true`, authorization `NONE`) is a policy exception. It requires all of the following:

- an entry in `policy/guardrails.json` `public_exceptions` for the exact function name;
- a justification of at least 10 non-blank characters;
- a `paved-road-platform` pull-request review link;
- an expiry date in the future;
- at most one reserved execution.

The live registry is empty. The test fixtures in `tests/fixtures/policy/public-exceptions.json` exercise both the accepted path and the rejected path.

## Consequences

- One resource instead of an API, stage, integration and permissions. That keeps the six-resource module and the policy small.
- Callers must sign requests with SigV4. Live smoke checks recorded anonymous HTTP 403 and successful signed health, greeting and counter requests ([smoke 2026-11-29](../evidence/aws-demo-smoke-2026-11-29.json), [operations 2026-12-05](../evidence/aws-operations-2026-12-05.json)).
- API Gateway features (usage plans, throttling per key, custom domains, WAF) are not available. Reserved concurrency is the only throttle. Authorized callers can still consume concurrency and credits.
- No public URL exception has ever been used in AWS ([acceptance record](../PROJECT_STATUS.md)).
