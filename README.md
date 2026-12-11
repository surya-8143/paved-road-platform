# Paved Road Platform

A small platform-engineering project for reproducible Python services, reviewed AWS serverless infrastructure, and local Kubernetes admission controls.

**Start with the [five-minute narrated demo](docs/demo/paved-road-demo.mp4) or the [engineering write-up](docs/BUILDING_PAVED_ROAD.md).** On December 5 the signed Lambda package served authenticated requests, persisted writes in DynamoDB and triggered a real alarm email during a controlled throttle. A reviewed repair restored service. Teardown and an independent audit verified removal of all six workload resources. The local Kubernetes deployment has a [Grafana dashboard](docs/LOCAL_MONITORING.md). Six deliberately unsafe PRs failed the hosted infrastructure gate. [Acceptance record](docs/PROJECT_STATUS.md)

```mermaid
flowchart LR
    Template[Service template] --> Consumer[Generated service]
    Consumer --> CI[Pinned GitHub Actions workflow]
    CI --> Images[Signed container index]
    CI --> ZIP[Signed Lambda ZIP]
    Images --> Argo[Argo CD and Kyverno]
    Argo --> Kind[Local Kubernetes]
    ZIP --> Operator[Operator reviews exact OpenTofu plan]
    Operator --> Lambda[AWS Lambda with IAM URL]
    Lambda --> Table[DynamoDB]
    Lambda --> Metrics[CloudWatch]
    Metrics --> Alarm[SNS email topic]
```

GitHub-to-AWS OIDC is unavailable in this managed Free Plan account. Cloud deployment uses an explicitly reviewed local plan with automatically refreshed temporary credentials. No production-readiness or zero-resource-cost claim is made. See the [acceptance record](docs/PROJECT_STATUS.md) for evidence and limitations.

## Repositories

- [Platform](https://github.com/surya-8143/paved-road-platform): shared CI, policy, infrastructure modules, operational scripts, and evidence.
- [Service template](https://github.com/surya-8143/paved-road-template): FastAPI, Lambda packaging, container, and service tests.
- [Generated demo service](https://github.com/surya-8143/paved-road-demo-service): signed multiarchitecture release and digest-pinned GitOps deployment.

## Supply-chain workflow

`.github/workflows/build-scan-sign.yml` is called by a service repository using a full commit SHA.

1. Install hash-locked Python dependencies, lint, run tests, build the Lambda ZIP twice, and exercise it in an isolated container.
2. Scan the ZIP's actual contents; reject HIGH or CRITICAL vulnerabilities, scanner errors, or an empty inventory.
3. Build AMD64 and ARM64 images on native GitHub-hosted runners. Smoke-test and scan each image. Preserve the exact built images as immutable workflow artifacts.
4. Only after all gates pass, separate main-push jobs push those images, sign their digests, attest their CycloneDX SBOMs, and verify the expected workflow and source identity.
5. Sign the multiarchitecture index, Lambda ZIP, and a release manifest binding the image digests, source commit, ZIP hash, and Lambda SBOM hash.

Pull requests have read-only build permissions and never publish. Privileged jobs execute only pinned platform helpers. There are no long-lived AWS or signing keys in this workflow. Tool downloads and GitHub Actions are pinned. A deliberately vulnerable fixture proves that scanner findings block the gate.

## Local checks

Use Ubuntu/WSL and Python 3.12:

```bash
python3 scripts/install_tools.py trivy cosign conftest tofu actionlint
export PATH="$HOME/.local/bin:$PATH"
python3 -m unittest discover -s tests -v
actionlint
```

To exercise the negative security case (failure is expected):

```bash
python3 scripts/scan_artifact.py fs tests/fixtures/vulnerable build/negative-scan
```

The fixture intentionally pins an old Django and Jinja2 versions. It is never installed in or copied into a released service.

## Scope and limitations

Vulnerability results reflect the database available at scan time; a signature authenticates an artifact and signer, not its safety. Pinning reduces accidental change but requires deliberate updates. Public CI logs, signatures, and transparency-log entries disclose repository and build identity. GitHub's standard runners are free for public repositories; artifacts have short retention and are not permanent release storage.

See [project status](docs/PROJECT_STATUS.md), [local setup](docs/LOCAL_SETUP.md), and [version record](docs/VERSIONS.md). The [Kubernetes runbook](docs/KUBERNETES.md) covers setup, live enforcement checks and recovery. The [personal Free Plan runbook](docs/AWS_BOOTSTRAP.md) documents the selected cloud path, exact saved-plan workflow and limits. The [demonstration walkthrough](docs/DEMO_WALKTHROUGH.md) and [resume claims](docs/RESUME_CLAIMS.md) describe how to present the measured results accurately. Design choices are recorded as [architecture decision records](docs/ARCHITECTURE_DECISIONS.md), routine tasks have [runbooks](docs/runbooks/README.md), and measured numbers are collected in [metrics](docs/evidence/metrics.md).

Licensed under Apache-2.0.
