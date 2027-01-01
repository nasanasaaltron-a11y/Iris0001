# Release decision

**Current decision — development only.** The [verification record](EVIDENCE.md) lists missing checks. Treat these gates as proposed product acceptance criteria. A release candidate requires evidence and a separate user decision before distribution.

## Candidate checklist

- [ ] Map every in-scope story to code, tests and a result. Record any explicitly agreed deferral.
- [ ] Install the candidate from a clean archive on a target Windows device. Record Python version, launch, restart, migration and rollback.
- [ ] Pass `python scripts/check.py` from the candidate. Account for every skipped check. Review the actual diff for private data and regressions.
- [ ] Verify the responsive flow, keyboard access, offline mode and project boundaries. Include evidence from a real browser and the intended devices.
- [ ] Measure actual local assistant behavior, including a failed inference and a rejected remote model.
- [ ] Exercise approved Gmail, voice and remote integrations on controlled data. Include refusal, cancellation, expiry and unknown outcomes.
- [ ] Verify backup recovery, project-level privacy and the absence of unexpected outbound actions. No open critical or high-severity defects.
- [ ] Record limitations, support requirements, run instructions, tested commit, cost and rollback procedure.

## Decision rule

A leaked private record, unauthorized side effect, unrecoverable data loss or broken core journey blocks a release. Missing evidence stays **unverified**. A successful synthetic test satisfies only the tested simulation. Resolve the defect or obtain an explicit scope decision. Never lower the requirement to close a task.

After the gates pass, give the user a candidate summary with the precise build identifier and test evidence. Stop at the approval boundary. Do not publish, merge, deploy, send mail or change billing as part of release preparation.
