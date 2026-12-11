# Runbook: onboard a service

Reference: [ONBOARDING.md](../ONBOARDING.md), [KUBERNETES.md](../KUBERNETES.md), [AWS_BOOTSTRAP.md](../AWS_BOOTSTRAP.md).

1. In WSL, scaffold a new service from the template. The destination must not exist yet:
   ```bash
   python3 scripts/new_service.py my-service --owner surya-8143 \
     --template ../paved-road-template --destination ../my-service
   ```
2. Follow the generated `ONBOARDING.md`. Run the tests, build the container and create the GitHub repository.
3. Confirm that the service CI calls `build-scan-sign.yml` pinned to the full commit SHA in `deploy/releases.json` (`workflow_sha`), not to a branch or tag.
4. Push to `main` and wait for the signed release. Verify it with `scripts/verify_release.py` before you use it anywhere.
5. Local Kubernetes: add the digest-pinned manifests under the service's `gitops/` and an Argo CD Application. Then rerun `scripts/test_admission.py`.
6. AWS (needs a separate review): the runner accepts only `demo` and `template`. Adding a service requires a reviewed platform PR covering:
   - its runtime role in `bootstrap/`;
   - the `--service` choices in `scripts/deploy_free_plan.py` and `Invoke-FreePlan.ps1`;
   - a pinned entry in `deploy/releases.json`.

   Scaffolding a service never extends this allowlist automatically.
7. Optional: measure lead time with `scripts/measure_onboarding.py`. The result is a local measurement, not a cloud deployment.
