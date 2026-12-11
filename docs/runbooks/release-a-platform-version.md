# Runbook: release a platform version

Platform versions are commit SHAs, not tags. A service calls `.github/workflows/build-scan-sign.yml@<full-sha>`. The cloud runner then trusts only releases signed by that exact workflow SHA. References: [SUPPLY_CHAIN_EVIDENCE.md](../SUPPLY_CHAIN_EVIDENCE.md), [AWS_BOOTSTRAP.md](../AWS_BOOTSTRAP.md).

1. Merge the platform change to `main` after `Platform checks` passes. Branch protection requires that check, including for admins. Record the merge commit SHA.
2. In each consumer repository (template, demo), open a PR that updates the `uses: surya-8143/paved-road-platform/.github/workflows/build-scan-sign.yml@<sha>` line in `.github/workflows/ci.yml` to the new full SHA.
3. When the consumer merges to `main`, the workflow builds, scans and pushes images. `scripts/publish_release.sh` then:
   - verifies both architecture signatures against the workflow SHA;
   - creates and signs the multi-architecture index;
   - signs the Lambda ZIP;
   - writes and signs `release.json`, which binds the image digest, commit and ZIP and SBOM hashes.
4. Download the `verified-release` artifact. Check it independently:
   ```bash
   python3 scripts/verify_release.py --help   # exact repository, --commit and --workflow-sha
   ```
5. Pin the new release in `deploy/releases.json`. Set `workflow_sha` to the platform SHA and each service `commit` to the consumer commit that produced it. Commit that change through a reviewed PR.
6. Promote to Kubernetes by committing the new digest to `gitops/`. For AWS, run `plan`, then `apply`, then `smoke` with `Invoke-FreePlan.ps1`. The runner refuses releases that do not match `deploy/releases.json`.

Rollback means pinning a previously verified commit or digest through the same reviewed steps. Nothing is rebuilt at deploy time.
