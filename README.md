# uk-standing-consent-evidence

**Retrospective Revocation Evidence in UK Open Banking Variable
Recurring Payments. An executable case study of whether selected
resource representations distinguish payment histories with
different revocation states.**

Version 0.1.6, 8 December 2026. Arjun Garg.

## The two propositions

Each pair tests one proposition, named here and in the code:

- **P-provider** (Pair A and its companion pairs): "When the
  payment was initiated, no revocation the customer had given
  the provider was outstanding." The provider-side histories
  contain no subsequent re-authorisation of a revoked consent.
  P-provider is evaluated only within that restricted history
  model.
- **P-bank** (Pair B): "When the payment resource was created,
  the bank's consent status was AUTH."

Each script treats initiation and creation as the same instant —
the initiate and create events carry the same time in every
history. That is an assumption of the study, not a statement
about the standard or about any system.

## What this is

A case study of one question about the UK Open Banking Standard's
variable recurring payments (VRP), current version v4.0.1: **after
the fact, can the retrievable records decide whether the consent
was in force at the moment a payment was made?**

It is a case study built from the standard's published resource
representations. It is not a simulator of the standard, and it
implements no part of the standard's behaviour: it scripts
histories, projects them into the resource shapes the standard
defines for retrieval, and compares the projections.

**Everything here is simulated.** The bank, the provider (PISP),
the customer, the accounts, the amounts and the signing key are
inventions of the script in `src/simulate.py`. No bank was
observed; no real account, consent or payment is involved; the
"bank's" event signature uses a made-up HMAC key and proves
nothing about any real bank.

Every statement this README makes about the standard is sourced,
with the quoted sentence, in `docs/SOURCES.md`.

## How it works

Each history is an explicit list of timed events (authorise;
revoke at the provider; revoke at the bank; re-authenticate;
initiate and create the payment). A separate evaluator derives
the truth of the pair's proposition from the events alone. The
evidence an auditor can retrieve — the bank's consent resource,
the payment resource and the payment details — is a projection
of the same events into the standard's resource shapes. The
program asserts every expected result (derived truths,
comparisons, the timing check) and exits non-zero on any
mismatch; it also runs tests that a changed timestamp breaks a
pair's equality, that a malformed date-time is rejected, and
that a missing mandatory field is rejected.

Three different things are kept separate throughout:

- **Schema validity.** Every fixture is validated by JSON Schema
  Draft 7 validation against the schemas in the published
  OpenAPI file in `spec/`, with date-time format checking
  enabled. That is the only sense in which the fixtures are
  "valid": the validation does not check behaviour, does not
  check consistency between fields beyond what a schema states,
  and does not check that any real system would produce these
  records.
- **Consistency between fields.** The study checks consistency
  only where it says so: the comparison itself (byte equality of
  the projected records), the evaluator's status timeline against
  the consent resource's final status and update time (both are
  projections of the same events), and the event's `toe` against
  the revocation event it projects. No other cross-field
  consistency is checked or claimed.
- **Conformance of behaviour.** The scripts are not conformant
  behaviour and do not test it: history 2 in each pair breaks a
  rule of the standard on purpose (see the threat model below).

## Run it

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/simulate.py
```

`requirements.txt` pins every dependency. The run builds the
histories, validates every fixture, writes the evidence files to
`build/`, compares the evidence byte for byte, runs the tests
and assertions, and prints the results table. Expected outcomes
were written into `EXPECTED-OUTCOMES.md` before the code, in the
0.1.0 text and the later addenda; the run either matches them or
it does not.

## What it shows

| pair | evidence used | identical | finding |
|---|---|---|---|
| A | bank consent + payment + payment details | yes | undecidable |
| A (second run) | base evidence + provider's own revocation log | no | evidence differs — but the added record was written by the party being audited (the provider) |
| B | bank consent + payment + payment details | yes | undecidable |
| B (second run) | base evidence + bank's revocation event (signed, with `toe`) | no | the added record distinguishes these two histories, if it is available, complete and accurate |
| B (reasons kept) | bank consent (final resource carrying one retained StatusReason entry for the earlier cancellation) + payment + payment details | yes | undecidable |
| A-same-day | bank payment + payment details + both dashboards (consent resource excluded) | yes | not distinguished |
| A-same-day (second run) | the same evidence + a revocation time on the provider's dashboard entry | no | a time would distinguish them; the guidelines require only a date |
| A-next-day | provider dashboard: cancelled date against last-payment date | no | distinguished at date granularity, by a record the provider displays, for as long as it is kept |

**Pair A — revocation at the provider.** In history 2 the customer
revokes at the provider at 10:00 and the provider creates a payment
at 10:05 anyway. The bank never hears of the revocation, so the
three selected bank-resource representations are identical in the
two histories, where no revocation happened. P-provider is true in
history 1 and false in history 2, and the bank's records cannot
tell the two apart. Only the provider's own revocation log
distinguishes them — a record written by the party being audited.

One scope point, stated plainly: a provider's dashboard would
show the cancellation in history 2 and not in history 1 (the
dashboard projection below bears this out — the cancelled date is
present in A2's provider view and absent in A1's). Pair A
therefore concerns the bank's records only; what the customer
could see is Pair A-same-day's and A-next-day's question, not
this pair's.

**Pair B — revocation at the bank, then re-authentication.** In
history 1 the payment (10:05) precedes the bank-side revocation
(10:10); in history 2 the revocation (10:00) precedes the payment.
Both end with a re-authentication at 10:20. The consent resource
then shows status AUTH with StatusUpdateDateTime 10:20 in both,
and nothing in the consent, payment or payment-details resources
records the cancelled interval: the consent's StatusReason entries
carry a code, a description and a path — no date or time — and the
standard does not state that earlier reasons are kept after the
status changes again. The bank's revocation event is what
separates the histories: it is a signed notification carrying
`toe`, the time of the event (10:10 in history 1, 10:00 in
history 2). The notification is authored by the bank whose
conduct is being examined; its signature does not independently
establish the truth of the bank's assertion.

**Pair B (reasons kept).** This run is a hypothetical
retained-reason sensitivity test. It shows that even if an
earlier cancellation reason remained visible, a reason with no
time would not establish when the cancellation occurred. It is
not presented as a representation the standard prescribes or
permits. In the run, the final consent resource in both histories
carries one retained StatusReason entry for the earlier
cancellation, using the code the published schema's codeset
provides for cancellation by the customer — `CUST`,
"Cancellation requested by the Debtor"
(OBExternalStatusReason1Code) — with a description and a path,
and no time, because the schema has none. The records are still
byte-identical and the finding is still undecidable.

**Timing check (single history).** Revoked at the bank at 10:00,
re-authenticated at 10:03, payment created at 10:05. P-bank is
true, although the bank's revocation event (with `toe` 10:00)
precedes the payment: the event alone does not decide P-bank,
because the re-authentication at 10:03 is not in the event set.

**Customer dashboards (a second projection).** The study also
projects, for the provider-revocation histories (pairs A,
A-same-day and A-next-day), what the customer could see. It
implements every item the Customer Experience Guidelines make
mandatory in the two history views: for the bank's access
dashboard, all historic accesses with details of consent
parameters (Access History item 1, checklist 10e), and the
details — Consent granted; Consent expired/cancelled date;
ability to expand consent parameters; ability to expand consent
from an account and to account details; Consent status (Access
History item 2, checklist 10d); for the provider's consent
dashboard, all cancelled or expired consents including consent
parameters and a list of all payments initiated under them
(Consent history item 1, checklist 9e), the same detail set
(Consent history item 2, checklist 9d), and on the home page the
"Date Last Payment was made" and the "Total paid till to date"
(Principle 2, item 2, checklist 9d). Status flags are the
guidelines' three — Active, Cancelled, Expired. Dates only: no
requirement on the guideline pages read requires a time to be
shown. The guidelines mandate the provider's payment list but do
not specify its per-payment fields or a per-payment date; each
entry in the projection carries the instruction identification,
amount, status and date. A consent whose final state is active
shows no cancelled date: after a re-authentication the bank must
mark the status back to "Authorised" (checklist 17d), and no
requirement was found that the earlier revocation remain shown.
Where the provider has called DELETE after a revocation at the
provider, the bank's history shows the consent as cancelled
(revoked) at the PISP — the bank's history must include consents
cancelled at the PISP — with the DELETE's date as the cancelled
date. Dashboards are not projected for the bank-revocation
histories (Pair B and its runs): the model does not represent
the provider learning of a cancellation at the bank, so no
dashboard view of those histories is generated.

Recommended ("should") dashboard items **not** projected: the
bank's payment-history list for active consents, and its payment
list or total for cancelled/expired consents (Payment History
items 1–2); the bank making clear whether the reason for a
historic connection is cancelling or expiry (Principle 3
narrative); and the provider's payment-history page list or
per-consent totals (Consent history item 3; Payment history
item 1).

**Pair A-same-day — revocation at the provider, where the
dashboards carry only the day.** (This pair replaces the version
in 0.1.3, which was withdrawn because it reached "identical" only
by reducing the bank's payment creation time to a date, although
the bank's record carries that time in full; no value in a bank
resource is reduced in any comparison in this version.) History
1: payment initiated and created at 10:05; the customer revokes
at the provider at 10:10; the provider stops and calls DELETE at
10:10. History 2: the customer revokes at the provider at 10:00;
the provider does not stop and initiates the payment anyway
(created at 10:05); the provider calls DELETE at 10:10. The
evidence at audit time is the bank's payment resource and payment
details, the bank's access dashboard history and the provider's
consent dashboard history. The consent resource is left out of
the evidence in both histories, because the standard does not
state what a GET returns after DELETE — and, for the same reason,
no consent file is generated for any history after DELETE. Every
evidence file is byte-identical across the two histories, with
nothing reduced: the payment records carry the same creation
time (10:05) in both, and each dashboard shows the same granted
date, the same cancelled date (the day, in both histories) and
the same status — the dashboards show a cancelled date and no
time, so the 10:00 and 10:10 revocations land on the same date.
P-provider is true in history 1 and false in history 2. Finding:
**not distinguished**. The rule broken in history 2 is the
provider's duty to cease initiating future payment orders once
the customer has revoked.

**Pair A-same-day, second run.** The same two histories, with one
counterfactual field added: a revocation time on the provider's
dashboard entry (10:10 in history 1, 10:00 in history 2). The
evidence now differs. Finding: **a time would distinguish them;
the guidelines require only a date**.

**Pair A-next-day — a payment made the day after a revocation.**
History 1: the payment is made on day one at 09:55; the customer
revokes at the provider at 10:00; the provider stops and calls
DELETE at 10:00. History 2: the customer revokes at the provider
on day one at 10:00; the provider does not stop; the payment is
made on day two at 10:05; the provider calls DELETE on day two
at 10:10. What the two histories require, and what happens:

| required action | history 1 | history 2 |
|---|---|---|
| payment initiated before any revocation | occurs — 09:55, before the 10:00 revocation | does not occur — the only payment is initiated after the revocation |
| provider ceases to initiate after the revocation | occurs — no initiation after 10:00 | does not occur — it initiates on day two |
| provider calls DELETE on the consent | occurs — day one, 10:00 | occurs — day two, 10:10 |

On the provider's dashboard, history 1's last payment is not
after its cancelled date (both fall on day one); in history 2 the
cancelled date (day one) precedes the last-payment date (day
two). What this shows: these two histories are told apart by
dates — the dashboard itself shows a payment made after the
consent was cancelled. What it does not show: that a
last-payment date settles every earlier payment under a consent.
The finding holds for as long as the dashboard history is kept,
its duration being, per the guidelines, in the firm's
competitive space.

**Not covered.** The study does not cover: an event for another
consent; an event issued late or with a wrong time; several
revocations with only one kept; a revocation and a payment at the
same instant; or a provider that suppresses its log.

## Threat model

History 2 in each pair is not a compliant flow. It requires a
party to break a rule of the standard, and the findings should be
read with that attached:

| pair | party being audited | rule broken in history 2 | not modelled |
|---|---|---|---|
| A | the provider (PISP) | On revocation at the provider, "The TPP must cease to initiate any future payment orders or Funds Confirmations using the VRP Consent" and "The TPP must call the DELETE operation on the VRP Consent resource" (Variable Recurring Payments API Profile, § Consent Revocation). The provider in history 2 does neither and initiates the 10:05 payment. | suppressed records; a falsified event; an independent witness; clock disagreement; a payment in flight |
| A-same-day | the provider (PISP) | The provider must cease to initiate future payment orders once the customer has revoked (same Profile duty). In history 2 the provider initiates the 10:05 payment after the 10:00 revocation; it does call DELETE, at 10:10. | suppressed records; a falsified event; an independent witness; clock disagreement; a payment in flight |
| B | the bank (ASPSP) | The bank processes the 10:00 revocation — it marks the consent `CANC` and issues the revocation event — then accepts the 10:05 payment, contrary to "The ASPSP must fail any future payment order request using the ConsentId" (Variable Recurring Payments API Profile, Consent Revocation) and "A `domestic-vrps` can only be created if its corresponding `domestic-vrp-consents` resource has the Status of `AUTH`" (Domestic VRPs, POST /domestic-vrps). The same section requires the bank to revoke the provider's access, for example by revoking its access token; history 2 supposes that did not prevent the payment. | suppressed records; a falsified event; an independent witness; clock disagreement; a payment in flight |

## Event availability

The VRP profile requires the bank to make a cancellation
notification available and inform the provider. The general
event profiles describe optional or conditional delivery
mechanisms. This study does not resolve how these provisions
interact in every deployment. It does not assume that a
notification was received, retained or available to the
retrospective evaluator.

The event's subject fields follow the Event Notifications data
dictionary (v4.0). Its OBEventSubject1/subject_type row reads, in
full:

> | subject_type | 1..1 | OBEventSubject1/subject_type | Subject
> type for the updated resource. | Max128Text |
> http://openbanking.org.uk/rid_http://openbanking.org.uk/rty | |

The fixture's `subject_type` is set to the value that row lists,
exactly as listed. The `rid` claim carries the consent's resource
identifier; the `rty` claim is required but the standard fixes no
value for a VRP consent, so the value used
("domestic-vrp-consent") is this fixture's choice; the `rlk`
version is a short text form for which no string is prescribed
("4.0.1" used). Two further rows of the same dictionary, for the
consent-authorization-revoked event itself:

> | reason | 0..1 |
> `urn:uk:org:openbanking:events:consent-authorization-revoked/reason`
> | Reason for the Consent Authorization Revoked event. |
> OBExternalEventConsentAuthorizationRevokedReason1Code | |
>
> | subject | 0..1 |
> `urn:uk:org:openbanking:events:consent-authorization-revoked/subject`
> | The subject of the event. | OBEventSubject1 | |

So for this event the subject is optional (occurrence 0..1) and a
reason field exists (also 0..1). The dictionary's note adds that
the subject claim must be populated if the notification does not
also carry a resource-update event; this fixture's notification
carries no resource-update event, so its subject is populated,
and it does not use the reason field.

## Customer-held evidence

What the customer themselves could show **in a form they can
keep** is outside the evidence examined by this study. The
dashboards' required content is projected (see "Customer
dashboards" above), but a dashboard display is not a record
issued to the customer. The Customer Experience Guidelines make
revocation confirmation recommended ("should"), not mandated,
and notifications are expressly "purposefully not mandated"; no
requirement was found for a written or durable confirmation, or
a reference, that the customer can keep; and no retention period
for dashboard history is set — its duration is expressly left to
each firm. This paragraph reports what the guidelines require;
it does not say what any customer in fact holds.

## What providers document

The standard requires only a cancellation date on the
dashboards. The public developer documentation of several
providers of UK variable recurring payments was read for what
they record about a revocation. Some document a revocation
time on the mandate or consent itself, one of them with a
field for who revoked. Others document only the time of a status-change
event. None states how long these records are kept. These are
the provider's own records, and the provider is the party
whose conduct pair A examines. Details, quotations and
addresses are in docs/PRACTICE.md.

## What it does not show

- It does not show that any real bank or provider behaves as
  history 2 scripts them. No bank was observed. The histories are
  constructions against the standard's data model, not fieldwork.
- It does not show that the standard is defective.
- It does not show that banks lack internal records. It shows
  only what the retrievable resources — the ones the standard
  defines for retrieval — can and cannot decide.
- It does not show that any provider has ignored a revocation.
- It does not show that any field is universally necessary. The
  findings are about these resource representations and these
  histories.
- Pair B's second run depends on the bank's event notification
  being available to the auditor; see the event availability
  section above for what this study does and does not assume
  about that.

## Attribution

The two-history argument — two worlds that agree on the records
and differ on the fact — is due to Zhao et al., "Auditable Claims
about AI Agents", arXiv:2610.07459. Its application to payments,
including the destination-binding case this study's Pair B
follows, is set out in the individual Internet-Draft
draft-garg-audit-authorization-in-force-00.

## Licence and provenance

The original code and text in this package are licensed under the
Apache License, Version 2.0 (see `LICENSE`) — the same licence
the destination-binding-verifier project uses.

The two files in `spec/` are the publisher's, copied verbatim.
Each carries its own licence block (`info.license`: the Open
Banking open-licence). The publisher's copyright and permission
text is reproduced verbatim in `THIRD-PARTY-NOTICES.md` and in
`spec/LICENCE`, from the publisher's licence page (address and
date read are recorded in both files). Upstream:
OpenBankingUK/read-write-api-specs, release v4.0.1-Update-1,
whose tag's full commit identifier is
484a1795680d9852600247878b9fd2bfe584c0aa. File hashes:
`spec/vrp-openapi.json` ("OBL VRP Profile", version 4.0.1,
SHA-256 aad3a137f671e2d0cef7c4a8925992da80347f51092129d08a95dd8e3fb0a4e6)
and `spec/event-notifications-openapi.json` ("Event Notification
API Specification - TPP Endpoints", version 4.0.1, SHA-256
b2e1958a26be12244cad11c2b8f935a0618abc53eab0839b53d3c9671601cbf2).

## Sources

Every statement this README makes about the standard — the VRP
profile's revocation duties, the resource shapes, the event data
dictionary, the status-reason codeset, and the dashboard
requirements — is listed in `docs/SOURCES.md` with its document,
version, section or requirement number, address, and the quoted
sentence.

## Layout

- `EXPECTED-OUTCOMES.md` — the outcomes written before the code,
  with the addenda for each revision.
- `src/simulate.py` — the event scripts, evaluator, projection,
  validator, comparator, tests and assertions.
- `spec/` — the published OpenAPI files, verbatim, with the
  publisher's licence text in `spec/LICENCE`.
- `docs/SOURCES.md` — the sourced statements about the standard.
- `docs/PRACTICE.md` — what providers' public documentation says about revocation records (added in 0.1.6; documentation only).
- `THIRD-PARTY-NOTICES.md` — the publisher's copyright and
  permission text for the files in `spec/`.
- `LICENSE` — Apache License, Version 2.0, for the original code.
- `requirements.txt` — pinned dependencies.
- `build/` — generated evidence files, including each
  provider-revocation history's `dashboards.json` (regenerated by
  every run).
- `build-output.txt` — the output of the clean-environment run.
