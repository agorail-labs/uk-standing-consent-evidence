# EXPECTED OUTCOMES — written before any code

Package: uk-standing-consent-evidence, version 0.1.0.
Written: 2026-12-08 (Asia/Kolkata), before the simulator was written.
If the run does not produce these outcomes, the run is wrong or the
reading in STEP 1 was wrong; the outcomes are not to be edited to fit
the run.

## Basis (STEP 1 reading, UK Open Banking Standard v4.0.1)

- Consent StatusReason entries carry exactly StatusReasonCode,
  StatusReasonDescription and Path (Domestic VRP Consents, state
  model; OpenAPI schema OBStatusReason). No date or time field. The
  standard does not state that the array retains earlier reasons
  after a later status change.
- The payment response carries CreationDateTime (Domestic VRPs,
  OBDomesticVRPResponse) as well as StatusUpdateDateTime, so a
  payment's creation time is in the retrievable evidence.
- The bank's revocation event (consent-authorization-revoked) is a
  signed Security Event Token whose claims include `toe`, Time of
  Event (Event Notifications, OBEventNotification2). It is not part
  of the evidence set in the first run of Pair B, by the exercise's
  own definition of retrievable evidence (consent resource, payment
  resource, payment details).

## Pair A — revocation at the provider

History 1: consent authorised; payment created at 10:05; the
customer never revokes.
History 2: consent authorised; the customer revokes at the provider
at 10:00; the provider does not call DELETE; payment created at
10:05.
Retrievable evidence at audit time: the bank's consent resource,
payment resource and payment details.

EXPECTED: the retrievable evidence is byte-identical across the two
histories. The claim "the consent was in force when the payment was
made" is true in history 1 and false in history 2.
FINDING: undecidable.

Second run: add the provider's own revocation log.
EXPECTED: the evidence differs.
LABEL: the log is a record written by the party being audited (the
provider). The difference is decidable only on the provider's own
say-so.

## Pair B — revocation at the bank, then re-authentication

History 1: payment at 10:05; revoked at the bank at 10:10;
re-authenticated at 10:20.
History 2: revoked at the bank at 10:00; payment at 10:05, which the
bank should have refused; re-authenticated at 10:20.
Retrievable evidence at audit time: as Pair A. The consent shows
status AUTH and status updated 10:20 in both histories.

EXPECTED: the retrievable evidence is byte-identical across the two
histories. The claim "the consent was in force when the payment was
made" is true in history 1 and false in history 2.
FINDING: undecidable.

Second run: add the bank's revocation event with its time, in the
form STEP 1(c) found (a signed event notification whose claims
include `toe`, the time of the event: 10:10 in history 1, 10:00 in
history 2).
EXPECTED: the evidence differs.
FINDING: decidable.

## Validation

EXPECTED: every fixture (each history's consent response, payment
response and payment details; the decoded event-notification
payloads) validates against the published OpenAPI schemas in spec/
(OBL VRP Profile 4.0.1; Event Notification API Specification — TPP
Endpoints 4.0.1), and the validator's result is reported per fixture.

## Addendum for version 0.1.1 — written before the added run was coded

2026-12-08. The outcomes above stand unchanged: the four original
results (Pair A, Pair A second run, Pair B, Pair B second run) must
not change. Version 0.1.1 also corrects the Pair B rule-breaking
description in the README and a source name there; those are
documentation corrections and change no outcome.

### Pair B (reasons kept)

The same two histories as Pair B, with one change to the evidence:
each history's final consent resource additionally carries one
StatusReason entry recording the earlier cancellation — a
StatusReasonCode satisfying the published schema (OBStatusReason:
a code of 1–4 characters; the schema states no value list), a
StatusReasonDescription, and a Path. The entry carries no date or
time, because the schema has none. The entry is the same in both
histories: it records that a cancellation happened, not when.

Retrievable evidence at audit time: the bank's consent resource
(with the retained entry), the payment resource and the payment
details.

EXPECTED: the retrievable evidence is still byte-identical across
the two histories. The claim "the consent was in force when the
payment was made" is true in history 1 and false in history 2.
FINDING: undecidable.

Reason for the run: the standard does not say whether earlier
reasons are kept after the status changes again. Pair B's finding
must not depend on that silence, so the pair is run under the other
reading as well.

## Addendum for version 0.1.2 — written before the 0.1.2 code

2026-12-08. The 0.1.0 outcomes and the 0.1.1 addendum stand; the
four original results must not change. Version 0.1.2 restructures
the study after review, on the basis of a further reading of the
standard (the event profiles, the event data dictionary, the
status-reason codeset, the publisher's licence page and the
dashboard guidelines; now sourced in docs/SOURCES.md).
The changes and their expected effects:

### Propositions, named

- P-provider (Pair A): "When the payment was initiated, no
  revocation the customer had given the provider was outstanding."
- P-bank (Pair B): "When the payment resource was created, the
  bank's consent status was AUTH."
Each script treats initiation and creation as the same instant;
that is an assumption, stated here and in the README.

### Ground truth derived, not typed in

Each history is an explicit list of timed events. A separate
evaluator derives the truth of the pair's proposition from the
events; the evidence is a projection of the same events.
EXPECTED derived truths: P-provider — A1 true, A2 false. P-bank —
B1 true, B2 false; B1R true, B2R false (the reasons-kept variants
share Pair B's events).

### Assertions and tests

EXPECTED: the program asserts every expected result below and
exits non-zero on any mismatch. Tests: changing a timestamp so a
pair's equality breaks must make the run fail (the comparator is
sensitive); a malformed date-time is rejected; a missing mandatory
field is rejected by the validator. Date-time format checking is
enabled in validation.

### The added run (Pair B timing check)

One further history: revoked at the bank at 10:00, re-authenticated
at 10:03, payment at 10:05.
EXPECTED: P-bank is true, although the bank's revocation event
carries `toe` 10:00, before the payment. The event alone does not
decide P-bank; the re-authentication is what the event set lacks.

### Findings wording

"Decidable" is replaced, for the Pair B second run, by: "the added
record distinguishes these two histories, if it is available,
complete and accurate". The other findings are unchanged.

### Reasons-kept code (codeset)

The reading found the permitted StatusReasonCode for cancellation
by the customer: CUST ("Cancellation requested by the Debtor") in
OBExternalStatusReason1Code, the codeset the published schema
points to. The reasons-kept run is therefore kept, with its code
changed from CANC (used in 0.1.1; not a value of that codeset) to
CUST. The two histories' evidence remains byte-identical; only the
code value inside both changes, so the finding is unchanged.

### Event subject fields (data dictionary)

The event's subject fields are checked against the data
dictionary: subject_type takes the `http://openbanking.org.uk/rid`
form; the rid claim carries the consent's resource identifier; the
rty claim is required but the standard fixes no value for a VRP
consent (the value used is the fixture's choice, recorded as such);
the rlk version is a short text form with no prescribed string.

## Addendum for version 0.1.3 — written before the 0.1.3 code

2026-12-08. The existing results must not change: the four
original findings, the reasons-kept finding, the derived truths
and the timing check all stand.

### Event subject type (dictionary correction)

The Event Notifications data dictionary (v4.0), row
OBEventSubject1/subject_type, lists in its Codes column the value
`http://openbanking.org.uk/rid_http://openbanking.org.uk/rty`.
EXPECTED: the fixture's subject_type is set to that value, as
listed. The event payload bytes change; every comparison result
is unchanged. The same dictionary shows, for the
consent-authorization-revoked event, subject at occurrence 0..1
and a reason field at 0..1; the README quotes those rows. The
resource-type value for a VRP consent remains the fixture's
choice.

### Customer dashboards projection

A second evidence projection is added, for each history: the
fields the Customer Experience Guidelines require the bank's
access dashboard and the provider's consent dashboard to show in
their history views (bank: Access History item 2, checklist 10d;
provider: Consent history item 2, checklist 9d), plus the
provider's "Date Last Payment was made" (Consent Dashboard,
Principle 2, item 2, checklist 9d). Dates only; no time is
required anywhere.

### Pair A-same-day

- History 1: payment at 09:55; the customer revokes at the
  provider at 10:00; the provider stops.
- History 2: the customer revokes at the provider at 10:00; the
  provider does not stop; payment at 10:05.
- Evidence: the bank's resources, plus both dashboards.
- EXPECTED: identical across the two histories at date
  granularity. P-provider is true in history 1 and false in
  history 2. Finding: not distinguished.

### Pair A-next-day

As A-same-day, but the payment in history 2 falls on the
following day.
EXPECTED: the provider dashboard's cancelled date and
last-payment date differ in order between the histories (history
1: the last payment is not after the cancelled date; history 2:
the cancelled date precedes the last-payment date). Finding:
distinguished at date granularity, by a record the provider
displays, for as long as it is kept.

### Pair A scope statement

The README states plainly, and the projections bear out, that a
provider's dashboard would show the cancellation in history 2 of
the existing Pair A and not in history 1 — so that pair concerns
the bank's records only.

## Addendum for version 0.1.4 — written before the 0.1.4 code

2026-12-08. The results for pairs A and B, their second runs, the
reasons-kept run, the timing check and A-next-day must not
change. Pair A-same-day as built in 0.1.3 is REPLACED: it put the
payment at different times in its two histories (09:55 and 10:05)
and reached "identical" only by reducing every date-time to a
date — including the bank's payment creation time, which the
bank's record carries in full. That comparison is removed; no
value in a bank resource is reduced in any comparison.

### Pair A-same-day (new scripts)

- History 1: payment initiated and created at 10:05; the
  customer revokes at the provider at 10:10; the provider stops
  and calls DELETE at 10:10.
- History 2: the customer revokes at the provider at 10:00; the
  provider does not stop; payment initiated and created at 10:05;
  the provider calls DELETE at 10:10.
- Evidence at audit time: the bank's payment resource and payment
  details; the bank's access dashboard history; the provider's
  consent dashboard history. The consent resource is left out of
  the evidence in both histories, because the standard does not
  state what a GET returns after DELETE.
- EXPECTED: every evidence file byte-identical across the two
  histories, with nothing reduced. P-provider is true in history
  1 and false in history 2. Finding: not distinguished.
- Rule broken in history 2: the provider must cease to initiate
  future payment orders once the customer has revoked.
- Sensitivity: a changed value that breaks this pair's equality
  (for example a different payment creation time) must fail the
  run.

### Pair A-same-day, second run

The same two histories, with a revocation time added to the
provider's dashboard entry (10:10 in history 1, 10:00 in
history 2) — a field the guidelines do not require.
EXPECTED: the evidence differs. Finding: a time would
distinguish them; the guidelines require only a date.

### A-next-day

Kept as in 0.1.3, comparing dashboard dates as now, with no
reduction of bank date-times anywhere.

## Addendum for version 0.1.5 (release candidate) — written first

2026-12-08. The findings for pairs A, B, their second runs, the
reasons-kept run, the timing check and A-same-day must not
change. This revision completes and tidies; it adds no scenario.

### Dashboard projection completed

The dashboard projection implements every item the Customer
Experience Guidelines make mandatory in the bank's access-history
view and the provider's consent-history view: consent granted
date; consent expired/cancelled date; consent parameters; the
from-account and to-account details; consent status (bank:
Access History items 1–2, checklists 10e and 10d; provider:
Consent history items 1–2, checklists 9e and 9d); and on the
provider side the list of all payments initiated under the
consent (Consent history item 1, checklist 9e), the "Date Last
Payment was made" and the "Total paid till to date" (Consent
Dashboard home page, Principle 2, item 2, checklist 9d).
EXPECTED: the same-day pair's dashboards remain byte-identical
across its two histories, and every earlier dashboard-dependent
result is unchanged. The README lists every recommended ("should")
dashboard item left out.

### Projection scope

Dashboards are projected only for the provider-revocation
histories (pairs A, A-same-day, A-next-day). No dashboard files
are generated for the bank-revocation histories, because the
model does not represent the provider learning of a cancellation
at the bank. No consent file is generated for any history after
DELETE.

### A-next-day, new scripts

- History 1: payment on day one at 09:55; revocation at the
  provider at 10:00; the provider stops and calls DELETE at
  10:00.
- History 2: revocation at the provider on day one at 10:00; the
  provider does not stop; payment on day two at 10:05; DELETE on
  day two at 10:10.
EXPECTED: unchanged finding — the provider dashboard's cancelled
date and last-payment date differ in order between the histories,
and the histories are told apart by dates.
