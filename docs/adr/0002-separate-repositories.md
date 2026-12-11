# 0002. Separate application, platform and consumer repositories

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 1 on 2026-12-11; wording unchanged)

The platform owns shared CI, release verification, policy and cluster setup. The template owns a small application and its dependency locks. A third repository generated through GitHub proves a consumer can call the pinned platform workflow. This separates reusable platform behavior from application onboarding without pretending three repositories alone create a platform.
