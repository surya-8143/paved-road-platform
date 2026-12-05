# Onboard a service

Run with Python 3.12 and Git installed:

```bash
python scripts/new_service.py my-service --owner surya-8143 \
  --template ../paved-road-template --destination ../my-service
```

The destination must not exist. The script copies source and locked CI configuration, excludes ignored
secrets/builds, rejects path traversal and symlinks, and writes service metadata and a registration checklist.
Use the generated `ONBOARDING.md` to run tests, build the container and create the repository.

Cloud access is a separate review: register the immutable GitHub repository ID, bounded runtime role and
verified signed release in the platform. Current cloud deployment is deliberately limited to the two reviewed
`demo` and `template` services. Creating a local repository does not silently extend that allowlist.
The account's provider restriction prevents the original automatic GitHub-to-AWS onboarding path.

## Measured local onboarding

```bash
python scripts/measure_onboarding.py --template ../paved-road-template \
  --output build/onboarding.json
```

This creates three fresh temporary source trees and measures scaffolding, Docker build and successful HTTP
smoke. Existing Docker caches are allowed and disclosed. Each smoke container is removed by its cleanup trap;
only the three named trial images remain cached. Unrelated running containers must remain unchanged.
This is a local lead-time measurement, not three fresh cloud deployments or a cold-machine benchmark.
The earlier 221-second GitHub run is separately a CI duration, not total onboarding time.
