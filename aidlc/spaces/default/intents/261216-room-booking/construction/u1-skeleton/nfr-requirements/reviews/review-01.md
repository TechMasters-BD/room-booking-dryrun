## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T10:37:29Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/reliability-requirements.md > NFR5.2 (also functional-design/rules.md > BR3.2) | NFR5.2 says the API "never drops or alters existing ones", but memory.md records that U2 must add a PostgreSQL exclusion constraint to a table U1 already created (create-if-missing will not do that). Read literally, NFR5.2 forbids what U2 must do. BR3.2 allows later "indexes, checks or triggers", so the two files disagree. | Reword NFR5.2 to match BR3.2: existing columns and data are never dropped or changed, and later Units may add constraints, indexes and triggers idempotently. Carry the open question into the U2 hand-off. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/security-requirements.md > S1.2 vs functional-design/rules.md > BR1.2 | The new capacity cap of 1000 and name cap of 100 extend BR1.1 and BR1.2. The direction is sound: both are 422, consistent with NFR2, and they close a 500 path. But BR1.2 still says the 422 text is "Capacity must be a whole number of at least 1.", which is wrong for 1001. S1.2 gives no message for the upper bound. The NFR stage also does not say that rules.md and functional-spec.md must be updated to match. | Give the capacity upper-bound message in S1.2, for example "Capacity must be at most 1000.". Note that BR1.1 and BR1.2 (or their tests and Code Generation plan) pick up the limits, so the tests-first work has one source of truth. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/tech-stack-decisions.md > Name uniqueness ("unique index on lower(trimmed name) on both databases") | SQLite `lower()` folds ASCII only, and PostgreSQL `lower()` follows the database locale. "Ignoring case" can therefore differ between the two databases for non-ASCII names such as "Salle É". The same applies to the sort "ignoring case" in BR1.5. No requirement states the intended behaviour. | Either state that case-insensitivity is guaranteed for ASCII only, or define one rule, for example Unicode casefold in Python plus a stored normalised column. Add a test case with a non-ASCII name. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/security-requirements.md > S1.1 | The name limit says "100 characters" without saying whether it counts Unicode characters or bytes. It also does not say whether the check runs after trimming for both the length and the empty case. The 422 message is given only for "too long". | State the unit as Python `len` of the trimmed string, and keep BR1.1's "Room name is required." for the empty case. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/performance-requirements.md > P1.1 | "95th percentile ... checked by hand (browser network tab)" cannot actually be measured as a p95 by eye. The target is not really testable as written, although the Q1 = A decision accepts a manual check. | Reword the check to something a person can do: for example, ten consecutive calls each under 200 ms with 500 seeded rooms. Or keep the p95 wording and mark it as an indicative target. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/security-requirements.md > NFR2.1 pass check | The requirement covers 405, but the pass check lists only 422, 404 and 500. Nothing tests 405. | Add 405 to the pytest pass check. | New |
| R-07 | Minor | aidlc/spaces/default/intents/261216-room-booking/construction/u1-skeleton/nfr-requirements/traceability.json | The upstream IDs NFR1 to NFR5 are all covered, and NFR1 as N/A with a reason is correct. The local IDs (P, SC, O, S) are not listed. The NFR3.1 end-after-start check and NFR5.3 foreign key are not clearly traced to a U1 functional rule, since BR3.2 only says "checks". | Optional: add the local IDs to the traceability file. Name the end-after-start check and the foreign key explicitly in BR3.2 or BR3.3 so Code Generation builds them. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| (none listed in the dispatch; manual cross-check of NFR1 to NFR5 against traceability.json) | All five upstream IDs mapped | Coverage is complete. The findings above are wording and consistency points only. |

### Summary

The U1 NFR set is proportionate for a no-sign-in single-office app. Its targets are mostly testable, and nothing contradicts the team or project rules or the contracts. The added name and capacity limits fit the existing 422 behaviour. The points to weigh before approval are the NFR5.2 wording, which conflicts with U2's need to add constraints later, the unspecified capacity-limit message, and the case-folding difference between SQLite and PostgreSQL. None blocks implementation.
