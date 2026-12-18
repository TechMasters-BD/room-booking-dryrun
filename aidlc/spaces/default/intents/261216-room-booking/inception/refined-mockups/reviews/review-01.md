## Review

**Verdict:** READY
**Reviewer:** aidlc-product-lead-agent
**Date:** 2026-12-18T07:23:15Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md > M6 Find a room, and interaction-spec.md > DaySlots and RoomFinder | The two artifacts disagree on what "Book this room" does. M6 says it books straight away with the same times. The interaction spec says RoomFinder hands the chosen room and times to BookingForm (`initialRoomId`), so Sam would see the Book form first. A developer cannot tell which to build. A one-click booking also skips the 2-hour and quarter-hour checks Sam can see on the Book page. | Pick one behaviour. Either say it opens the Book page prefilled for Sam to confirm (which matches `initialRoomId`), or say it books immediately and add a confirm step and the success and error states for that action. Make both files say the same thing. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md > M1 and M4 | Nothing says what happens to the open page when Sam presses "Change" and saves a different name. My bookings could keep showing the previous person's list. Nothing says whether the match on `X-User` ignores case, so "Sam" and "sam" may be different people. This leaves the "two names for one thing" corner open. | Add one line: the current page reloads its data after a name change. State whether names are matched exactly or ignoring case, and keep that in line with FR3.2. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md > Page map | The page map doesn't say how Sam moves between pages (URL routes versus in-memory state). It also doesn't say what a browser refresh or Back does, or what happens if Sam opens a page directly without a name. M1 says "the page Sam asked for appears", which implies the page is remembered. | Add one sentence on page addressing, for example one URL per page with Back supported, and what a refresh does. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261216-room-booking/inception/refined-mockups/mockups.md > M3 Book page | The time lists offer 00:00 to 23:45, so Sam can easily build a booking that breaks the 2-hour limit or ends before it starts, for example by changing the start time while the end stays put. The page only learns this from a 422 after submit. Whether the end time follows a change to the start time is not stated (only the end date is). | State whether the end time re-follows the start time (keeping one hour) until Sam edits it. Say that the API 422 message is the only guard for the 2-hour limit. | New |

### Summary

The mockups cover every story (US1.1 to US5.1) with loading, empty, error and success states, consistent API error handling and a sound accessibility plan. They are implementable now. The one thing to settle before approving is the "Book this room" contradiction between the M6 mockup and the interaction spec, which would otherwise be settled during build. The Should Have pages are lighter on detail than the core ones, which is acceptable for stretch scope.
