# 0004. Patch and pin the container base based on observed findings

- Status: Accepted
- Date: 2026-11-21 (moved from `ARCHITECTURE_DECISIONS.md` section 3 on 2026-12-11; wording unchanged)

Initial Debian and Alpine builds failed the actual vulnerability gate. The selected Alpine image plus a pinned Kerberos update passed without ignore files or ignore-unfixed flags. This is a measured result for the database at build time, not a permanent assertion that Alpine is safer. Rebuilds must keep failing when newly disclosed HIGH/CRITICAL vulnerabilities appear.
