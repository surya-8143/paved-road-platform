# Eight pull requests rejected by policy

On December 4, 2026, each draft changed the platform's offline infrastructure example. GitHub Actions generated an OpenTofu plan using dummy provider credentials. Conftest then evaluated the planned resources. The logs below show each failure in the infrastructure validation step. None of these plans was applied. On December 11, 2026, two more drafts followed the same pattern; PR 12 is based on PR 10, which adds the cause-specific exception messages.

| Proposed change | Observed decision | Evidence |
| --- | --- | --- |
| A private NAT gateway | The resource type is outside the service allowlist. | [PR 1](https://github.com/surya-8143/paved-road-platform/pull/1) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311439802) |
| A log group without tags | The required ownership tags are missing. | [PR 2](https://github.com/surya-8143/paved-road-platform/pull/2) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311463484) |
| A table with 50 read units | The table configuration and aggregate read capacity exceed the allowed values. | [PR 3](https://github.com/surya-8143/paved-road-platform/pull/3) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311483158) |
| A Lambda configured for 2048 MiB | The function configuration is outside the profile. The provider also left two security fields unknown. | [PR 4](https://github.com/surya-8143/paved-road-platform/pull/4) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311503488) |
| An unauthenticated Function URL | The public URL has no matching policy exception. | [PR 5](https://github.com/surya-8143/paved-road-platform/pull/5) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311522956) |
| A 90-day log group | Log retention exceeds the seven-day ceiling. | [PR 6](https://github.com/surya-8143/paved-road-platform/pull/6) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/47311541678) |
| A wildcard IAM role and `s3:*` on `*` policy (plan section 16 case 7) | Both IAM resource types are outside the service allowlist. | [PR 11](https://github.com/surya-8143/paved-road-platform/pull/11) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/48742226529) |
| A public Function URL whose exception justification is `demo` | The justification is shorter than 10 non-blank characters, so the URL is unapproved. | [PR 12](https://github.com/surya-8143/paved-road-platform/pull/12) · [Run](https://github.com/surya-8143/paved-road-platform/actions/runs/48742498200) |

The previous service release also failed a [real dependency scan](https://github.com/surya-8143/paved-road-template/actions/runs/44573337693). Cluster admission was exercised separately with unsigned and wrongly signed images. [Admission results](evidence/admission-recreated-2026-11-20.json)
