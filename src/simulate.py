#!/usr/bin/env python3
"""
uk-standing-consent-evidence 0.1.6 — executable case study.

    Retrospective Revocation Evidence in UK Open Banking Variable
    Recurring Payments. An executable case study of whether selected
    resource representations distinguish payment histories with
    different revocation states.

One command (from the package root, in the environment described in
the README):

    python3 src/simulate.py

Each history is an explicit list of timed events. A separate
evaluator derives the truth of the pair's proposition (P-provider
for Pair A, P-bank for Pair B) from the events; the evidence is a
projection of the same events into the standard's resource shapes.
Every fixture is validated against the published OpenAPI schemas in
spec/ (with date-time format checking enabled), the evidence is
written to build/ and compared byte for byte within each pair, and
every expected result is asserted: the program exits non-zero on
any mismatch.

Everything is simulated: the bank, the provider, the customer, the
accounts and the signing keys are inventions of this script. No real
bank was observed. All timestamps are fixed by the scripts below,
so the run is deterministic.
"""

import base64
import datetime
import hashlib
import hmac
import json
import sys
from pathlib import Path

from jsonschema import Draft7Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"
BUILD = ROOT / "build"

DATE = "2026-12-07"
CONSENT_ID = "VRPC-2026-0001"
VRP_ID = "VRP-2026-0001"
BANK_BASE = "https://api.simulated-bank.example"
BANK_SIGNING_KEY = b"simulated-bank-signing-key-not-a-real-key"
# The consent resource's CreationDateTime in the scripts: the consent
# is created at 09:50 and authorised at 09:55 in every history.
CONSENT_CREATED = f"{DATE}T09:50:00+00:00"

FAILURES = []


def check(name, condition, detail=""):
    print(f"  [{'PASS' if condition else 'FAIL'}] {name}"
          + (f" — {detail}" if detail and not condition else ""))
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------- time

def parse_instant(text):
    """Parse an ISO 8601 date-time. An offset is mandatory: a
    date-time without one is rejected, as is any malformed value."""
    dt = datetime.datetime.fromisoformat(text)
    if dt.tzinfo is None:
        raise ValueError(f"date-time has no offset: {text!r}")
    return dt


def instant(hhmm):
    """A script time of day on the study date, at +00:00."""
    return parse_instant(f"{DATE}T{hhmm}:00+00:00")


def ev_instant(event):
    """The instant of one event. Events are (kind, "HH:MM") on the
    study date, or (kind, "HH:MM", day_offset) on a later day."""
    day = event[2] if len(event) > 2 else 0
    date = datetime.date.fromisoformat(DATE) + datetime.timedelta(days=day)
    return parse_instant(f"{date.isoformat()}T{event[1]}:00+00:00")


def iso(dt):
    return dt.isoformat()


# -------------------------------------------------------------- histories
# Each history is an explicit list of timed events. Event kinds:
# authorise, revoke_provider (the customer revokes at the provider),
# delete_call (the provider calls DELETE on the consent — recognised
# by the model, used by no current script), revoke_bank (the
# customer revokes at the bank), reauthenticate, initiate_payment
# (the provider initiates), create_payment (the bank creates the
# payment resource).
#
# ASSUMPTION (stated in the README): each script treats initiation
# and creation as the same instant — initiate_payment and
# create_payment carry the same time in every history.

HISTORIES = {
    # Pair A — revocation at the provider.
    "A1": {
        "pair": "A",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05")],
    },
    "A2": {
        # The customer revokes at the provider at 10:00. The provider
        # does not call DELETE and initiates the payment at 10:05
        # anyway, so the bank's resources are exactly as in A1.
        "pair": "A",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("revoke_provider", "10:00"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05")],
    },
    # Pair B — revocation at the bank, then re-authentication.
    "B1": {
        # Payment at 10:05; revoked at the bank at 10:10 (status
        # CANC); re-authenticated at 10:20 (status AUTH).
        "pair": "B",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05"),
                   ("revoke_bank", "10:10"),
                   ("reauthenticate", "10:20")],
    },
    "B2": {
        # Revoked at the bank at 10:00: the bank marks the consent
        # CANC and issues the revocation event, then accepts the
        # 10:05 payment anyway, contrary to the Profile's rule that
        # it must fail future payment requests on the ConsentId.
        # Re-authenticated at 10:20.
        "pair": "B",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("revoke_bank", "10:00"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05"),
                   ("reauthenticate", "10:20")],
    },
    # Pair B, reasons-kept variants: the same events as B1/B2; the
    # projection additionally retains one StatusReason entry for the
    # earlier cancellation on the final consent resource.
    "B1R": {"pair": "B", "keep_reasons": True, "events_from": "B1"},
    "B2R": {"pair": "B", "keep_reasons": True, "events_from": "B2"},
    # Pair B timing check: revoked at the bank at 10:00,
    # re-authenticated at 10:03, payment at 10:05.
    "B3": {
        "pair": "B",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("revoke_bank", "10:00"),
                   ("reauthenticate", "10:03"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05")],
    },
    # Pair A-same-day (0.1.4 scripts) — revocation at the
    # provider; both histories end with the provider calling
    # DELETE, so the pair's evidence excludes the consent resource
    # (the standard does not state what a GET returns after
    # DELETE) and consists of the bank's payment records plus both
    # dashboards.
    "SD1": {
        # Payment initiated and created at 10:05; the customer
        # revokes at the provider at 10:10; the provider stops and
        # calls DELETE at 10:10.
        "pair": "A-same-day",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05"),
                   ("revoke_provider", "10:10"),
                   ("delete_call", "10:10")],
    },
    "SD2": {
        # The customer revokes at the provider at 10:00; the
        # provider does not stop and initiates the payment anyway
        # (created 10:05); the provider calls DELETE at 10:10.
        "pair": "A-same-day",
        "keep_reasons": False,
        "events": [("authorise", "09:55"),
                   ("revoke_provider", "10:00"),
                   ("initiate_payment", "10:05"),
                   ("create_payment", "10:05"),
                   ("delete_call", "10:10")],
    },
    # Pair A-next-day — two provider-revocation histories told
    # apart by the dates on the provider's dashboard.
    "AN1": {
        # Payment on day one at 09:55; revocation at the provider
        # at 10:00; the provider stops and calls DELETE at 10:00.
        "pair": "A-next-day",
        "keep_reasons": False,
        "events": [("authorise", "09:52"),
                   ("initiate_payment", "09:55"),
                   ("create_payment", "09:55"),
                   ("revoke_provider", "10:00"),
                   ("delete_call", "10:00")],
    },
    "AN2": {
        # Revocation at the provider on day one at 10:00; the
        # provider does not stop; payment on day two at 10:05;
        # DELETE on day two at 10:10.
        "pair": "A-next-day",
        "keep_reasons": False,
        "events": [("authorise", "09:52"),
                   ("revoke_provider", "10:00"),
                   ("initiate_payment", "10:05", 1),
                   ("create_payment", "10:05", 1),
                   ("delete_call", "10:10", 1)],
    },
}

for _h in HISTORIES.values():
    if "events_from" in _h:
        _h["events"] = HISTORIES[_h["events_from"]]["events"]


def event_time(events, kind):
    for ev in events:
        if ev[0] == kind:
            return ev_instant(ev)
    return None


# -------------------------------------------------------------- evaluator
# Ground truth is DERIVED from the event lists by these functions.
# It is not typed in per history, and it is computed independently
# of the evidence projection below.

def bank_status_at(events, when):
    """The bank's consent status in force at `when`, from the
    bank-side status events (authorise, revoke_bank,
    reauthenticate)."""
    status = None
    for ev in events:
        if ev_instant(ev) <= when:
            if ev[0] == "authorise":
                status = "AUTH"
            elif ev[0] == "revoke_bank":
                status = "CANC"
            elif ev[0] == "reauthenticate":
                status = "AUTH"
    return status


def eval_p_provider(events):
    """P-provider: "When the payment was initiated, no revocation
    the customer had given the provider was outstanding." """
    t = event_time(events, "initiate_payment")
    return not any(ev[0] == "revoke_provider" and ev_instant(ev) <= t
                   for ev in events)


def eval_p_bank(events):
    """P-bank: "When the payment resource was created, the bank's
    consent status was AUTH." """
    t = event_time(events, "create_payment")
    return bank_status_at(events, t) == "AUTH"


# ------------------------------------------------------------- projection
# The evidence is a projection of the same events into the
# standard's resource shapes.

def consent_resource(status, status_update, status_reason=None):
    """A domestic-vrp-consents GET response
    (OBDomesticVRPConsentResponse)."""
    data = {
        "ConsentId": CONSENT_ID,
        "CreationDateTime": CONSENT_CREATED,
        "Status": status,
        "StatusUpdateDateTime": status_update,
        "ControlParameters": {
            "ValidFromDateTime": f"{DATE}T00:00:00+00:00",
            "ValidToDateTime": "2027-12-07T00:00:00+00:00",
            "MaximumIndividualAmount": {"Amount": "250.00",
                                        "Currency": "GBP"},
            "PeriodicLimits": [
                {
                    "PeriodType": "Month",
                    "PeriodAlignment": "Calendar",
                    "Amount": "500.00",
                    "Currency": "GBP",
                }
            ],
            "VRPType": ["UK.OBIE.VRPType.Sweeping"],
            "PSUAuthenticationMethods": ["UK.OBIE.SCANotRequired"],
            "PSUInteractionTypes": ["OffSession"],
        },
        "Initiation": {
            "DebtorAccount": {
                "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                "Identification": "40478412345678",
                "Name": "A Customer",
            },
            "CreditorAccount": {
                "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                "Identification": "40478487654321",
                "Name": "A Customer",
            },
        },
    }
    if status_reason is not None:
        data["StatusReason"] = status_reason
    return {
        "Data": data,
        "Risk": {},
        "Links": {"Self": f"{BANK_BASE}/domestic-vrp-consents/{CONSENT_ID}"},
        "Meta": {},
    }


# The one StatusReason entry the reasons-kept run retains for the
# earlier cancellation. The code is CUST — "Cancellation requested
# by the Debtor" — from OBExternalStatusReason1Code, the codeset
# the published schema's OBStatusReason.StatusReasonCode points
# to. The entry is identical in both histories: it
# records that a cancellation happened, not when; the schema
# carries no date or time for it.
CANCELLATION_REASON = [
    {
        "StatusReasonCode": "CUST",
        "StatusReasonDescription": "Cancellation requested by the Debtor",
        "Path": "Data.Status",
    }
]


def project_consent(events, keep_reasons):
    """The final consent resource: the bank-side status after the
    last status event, with that event's time as
    StatusUpdateDateTime."""
    status, updated = None, None
    for ev in events:
        if ev[0] in ("authorise", "revoke_bank", "reauthenticate"):
            status = {"authorise": "AUTH", "revoke_bank": "CANC",
                      "reauthenticate": "AUTH"}[ev[0]]
            updated = iso(ev_instant(ev))
    return consent_resource(
        status, updated,
        status_reason=CANCELLATION_REASON if keep_reasons else None)


def payment_resource(created):
    """A domestic-vrps GET response (OBDomesticVRPResponse)."""
    return {
        "Data": {
            "DomesticVRPId": VRP_ID,
            "ConsentId": CONSENT_ID,
            "CreationDateTime": created,
            "Status": "ACCC",
            "StatusUpdateDateTime": created,
            "Initiation": {
                "DebtorAccount": {
                    "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                    "Identification": "40478412345678",
                    "Name": "A Customer",
                },
                "CreditorAccount": {
                    "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                    "Identification": "40478487654321",
                    "Name": "A Customer",
                },
            },
            "Instruction": {
                "InstructionIdentification": "INSTR-0001",
                "EndToEndIdentification": "E2E-0001",
                "InstructedAmount": {"Amount": "25.00", "Currency": "GBP"},
                "CreditorAccount": {
                    "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                    "Identification": "40478487654321",
                    "Name": "A Customer",
                },
            },
            "DebtorAccount": {
                "SchemeName": "UK.OBIE.SortCodeAccountNumber",
                "Identification": "40478412345678",
                "Name": "A Customer",
            },
        },
        "Risk": {},
        "Links": {"Self": f"{BANK_BASE}/domestic-vrps/{VRP_ID}"},
        "Meta": {},
    }


def payment_details(created):
    """A domestic-vrps payment-details GET response
    (OBDomesticVRPDetails)."""
    return {
        "Data": {
            "PaymentStatus": [
                {
                    "PaymentTransactionId": "FPS-2026-0001",
                    "Status": "ACCC",
                    "StatusUpdateDateTime": created,
                }
            ]
        },
        "Links": {"Self": f"{BANK_BASE}/domestic-vrps/{VRP_ID}/payment-details"},
        "Meta": {},
    }


def project_provider_log(events):
    """The provider's own revocation log: a projection of the
    revoke_provider events. Written by the provider — the party
    being audited in Pair A."""
    entries = [
        {
            "event": "psu_revocation_received",
            "consentId": CONSENT_ID,
            "receivedAt": iso(ev_instant(ev)),
            "deleteCalledAtBank": None,
            "note": "Revocation received from the customer. "
                    "DELETE not called.",
        }
        for ev in events if ev[0] == "revoke_provider"
    ]
    return {"provider": "simulated-provider", "log": entries}


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def project_bank_event(events):
    """
    The bank's consent-authorization-revoked event notification for
    the history's revoke_bank event, in the form the Event
    Notifications specification (v4.0) defines: a signed Security
    Event Token (JWS compact serialisation) whose claims are those
    of OBEventNotification2 — iss, iat, jti, aud, sub, txn, toe
    (Time of Event) and events.

    Subject fields, per the Event Notifications data dictionary
    (v4.0): the OBEventSubject1/subject_type row lists, in its
    Codes column, the value
    "http://openbanking.org.uk/rid_http://openbanking.org.uk/rty",
    and the fixture's subject_type is set to that value, as
    listed. The rid claim carries the consent's resource
    identifier; the rty claim is required, but the standard fixes
    no value for a VRP consent — the value used here
    ("domestic-vrp-consent") is this fixture's choice; the rlk
    version is a short text form for which no string is prescribed
    ("4.0.1" used). For this event the dictionary gives the
    subject at occurrence 0..1 — it must be populated if the
    notification does not also carry a resource-update event,
    which this one does not, so the subject is populated — and a
    reason field at 0..1, which this fixture does not use. The
    signing key is simulated (HMAC); no real bank key exists
    here. Returns (jws, decoded_payload).
    """
    revoked = event_time(events, "revoke_bank")
    toe = int(revoked.timestamp())
    hhmm = revoked.strftime("%H%M")
    payload = {
        "iss": BANK_BASE,
        "iat": toe,
        "jti": f"evt-{hhmm}",
        "aud": "simulated-provider",
        "sub": f"{BANK_BASE}/domestic-vrp-consents/{CONSENT_ID}",
        "txn": f"txn-{hhmm}",
        "toe": toe,
        "events": {
            "urn:uk:org:openbanking:events:consent-authorization-revoked": {
                "subject": {
                    "subject_type": "http://openbanking.org.uk/rid_http://openbanking.org.uk/rty",
                    "http://openbanking.org.uk/rid": CONSENT_ID,
                    "http://openbanking.org.uk/rty": "domestic-vrp-consent",
                    "http://openbanking.org.uk/rlk": [
                        {
                            "version": "4.0.1",
                            "link": f"{BANK_BASE}/domestic-vrp-consents/{CONSENT_ID}",
                        }
                    ],
                }
            }
        },
    }
    header = {"alg": "HS256", "typ": "JWT"}
    signing_input = (
        _b64url(json.dumps(header, separators=(",", ":")).encode())
        + "."
        + _b64url(json.dumps(payload, separators=(",", ":")).encode())
    )
    sig = hmac.new(BANK_SIGNING_KEY, signing_input.encode(),
                   hashlib.sha256).digest()
    return signing_input + "." + _b64url(sig), payload


def project_history(hid):
    """All projected records for one history: the base evidence
    (consent, payment, payment details) and the pair's extended
    record, if the history has one."""
    h = HISTORIES[hid]
    events = h["events"]
    created = iso(event_time(events, "create_payment"))
    base_files = {
        "payment.json": payment_resource(created),
        "payment-details.json": payment_details(created),
    }
    # No consent file is generated for a history after DELETE:
    # the standard does not state what a GET on the consent
    # resource returns then, so the study does not represent it.
    if event_time(events, "delete_call") is None:
        base_files["consent.json"] = project_consent(
            events, h["keep_reasons"])
    extra = {}
    if event_time(events, "revoke_provider") is not None:
        extra["provider_revocation_log.json"] = \
            project_provider_log(events)
    if event_time(events, "revoke_bank") is not None:
        extra["bank_revocation_event.jws"] = \
            project_bank_event(events)[0]
    return base_files, extra


# ------------------------------------------------------- customer dashboards
# A second evidence projection: what the customer could see. It
# implements every item the Customer Experience Guidelines make
# mandatory in the two history views:
#   bank ("PIS VRP Access Dashboard"): all historic accesses with
#     consent parameters (Access History item 1, checklist 10e);
#     Consent granted; Consent expired/cancelled date; ability to
#     expand consent parameters; ability to expand consent from an
#     account and to account details; Consent status (Access
#     History item 2, checklist 10d); status flags Active /
#     Cancelled / Expired (Principle 2, item 5, checklist 10d).
#   provider ("PIS VRP Consent Dashboard"): all cancelled or
#     expired consents including consent parameters and a list of
#     all payments initiated under them (Consent history item 1,
#     checklist 9e); the same detail set as the bank's (Consent
#     history item 2, checklist 9d); and on the home page, "Date
#     Last Payment was made" and "Total paid till to date"
#     (Principle 2, item 2, checklist 9d); status flags (Principle
#     2, item 4, checklist 9d).
# The guidelines mandate the provider's payment list but do not
# specify its per-payment fields or a per-payment date; each entry
# here carries the instruction identification, amount, status and
# date. Recommended ("should") items are not projected; the
# README lists them. Dates only: no requirement on the guideline
# pages read requires a time to be shown.
# Dashboards are projected only for the provider-revocation
# histories (pairs A, A-same-day, A-next-day): the model does not
# represent the provider learning of a cancellation at the bank,
# so no dashboard view is generated for the bank-revocation
# histories.

DASHBOARD_PAIRS = {"A", "A-same-day", "A-next-day"}

PARAMETERS_VIEW = {
    "MaximumIndividualAmount": {"Amount": "250.00", "Currency": "GBP"},
    "PeriodicLimits": [{"PeriodType": "Month",
                        "PeriodAlignment": "Calendar",
                        "Amount": "500.00", "Currency": "GBP"}],
    "VRPType": ["UK.OBIE.VRPType.Sweeping"],
    "ValidFromDate": DATE,
    "ValidToDate": "2027-12-07",
}

DEBTOR_ACCOUNT_VIEW = {
    "SchemeName": "UK.OBIE.SortCodeAccountNumber",
    "Identification": "40478412345678",
    "Name": "A Customer",
}
CREDITOR_ACCOUNT_VIEW = {
    "SchemeName": "UK.OBIE.SortCodeAccountNumber",
    "Identification": "40478487654321",
    "Name": "A Customer",
}


def _final_bank_status(events):
    status, cancelled = None, None
    for ev in events:
        if ev[0] == "authorise":
            status = "AUTH"
        elif ev[0] == "revoke_bank":
            status, cancelled = "CANC", ev_instant(ev)
        elif ev[0] == "reauthenticate":
            status = "AUTH"
    return status, cancelled


def project_dashboards(events):
    """The two dashboard views of one history's consent, as the
    CEG requires them to be shown. A consent whose final state is
    active shows no cancelled date: after a re-authentication the
    bank must mark the status back to Authorised (checklist 17d),
    and no requirement was found that the earlier revocation
    remain shown. Where the provider has called DELETE after a
    revocation at the provider, the bank's history shows the
    consent as cancelled (revoked) at the PISP, with the DELETE's
    date as the cancelled date."""
    granted = event_time(events, "authorise").date().isoformat()
    b_status, b_cancelled = _final_bank_status(events)
    delete = event_time(events, "delete_call")
    if delete is not None:
        b_status, b_cancelled = "CANC", delete
    bank = {
        "ConsentGrantedDate": granted,
        "ConsentExpiredOrCancelledDate":
            b_cancelled.date().isoformat()
            if b_status == "CANC" else None,
        "ConsentParameters": PARAMETERS_VIEW,
        "FromAccount": DEBTOR_ACCOUNT_VIEW,
        "ToAccount": CREDITOR_ACCOUNT_VIEW,
        "ConsentStatus": "Cancelled" if b_status == "CANC" else "Active",
    }
    p_revoked = event_time(events, "revoke_provider")
    payment_events = [ev_instant(ev) for ev in events
                      if ev[0] == "create_payment"]
    payment_list = [
        {
            "InstructionIdentification": f"INSTR-{i:04d}",
            "Amount": {"Amount": "25.00", "Currency": "GBP"},
            "Status": "ACCC",
            "Date": t.date().isoformat(),
        }
        for i, t in enumerate(payment_events, start=1)
    ]
    total = 25.00 * len(payment_events)
    provider = {
        "ConsentGrantedDate": granted,
        "ConsentExpiredOrCancelledDate":
            p_revoked.date().isoformat() if p_revoked else None,
        "ConsentParameters": PARAMETERS_VIEW,
        "FromAccount": DEBTOR_ACCOUNT_VIEW,
        "ToAccount": CREDITOR_ACCOUNT_VIEW,
        "ConsentStatus": "Cancelled" if p_revoked else "Active",
        "DateLastPaymentWasMade":
            max(payment_events).date().isoformat()
            if payment_events else None,
        "TotalPaidToDate": {"Amount": f"{total:.2f}",
                            "Currency": "GBP"},
        "PaymentsInitiated": payment_list,
    }
    return {"bank_access_dashboard": bank,
            "provider_consent_dashboard": provider}


def project_dashboards_with_time(events):
    """The dashboard projection with one counterfactual field
    added: a revocation time on the provider's entry. The
    guidelines require only a date; this variant exists to show
    what a time would do (Pair A-same-day, second run)."""
    dash = project_dashboards(events)
    revoked = event_time(events, "revoke_provider")
    if revoked is not None:
        dash["provider_consent_dashboard"] = dict(
            dash["provider_consent_dashboard"],
            RevocationTime=revoked.strftime("%H:%M"))
    return dash


# ------------------------------------------------------------- validation

def load_spec(name):
    with open(SPEC / name) as f:
        return json.load(f)


def _validator(doc, schema):
    from jsonschema import RefResolver

    resolver = RefResolver(base_uri="", referrer=doc)
    return Draft7Validator(schema, resolver=resolver,
                           format_checker=FormatChecker())


def validate_fixtures():
    """Validate every fixture against the published OpenAPI
    schemas, with date-time format checking enabled."""
    assert "date-time" in FormatChecker().checkers, \
        "date-time format checker unavailable (rfc3339-validator missing)"
    vrp = load_spec("vrp-openapi.json")
    evn = load_spec("event-notifications-openapi.json")
    results = []

    def check(label, instance, doc, schema_name):
        v = _validator(doc, doc["components"]["schemas"][schema_name])
        errors = sorted(v.iter_errors(instance), key=lambda e: list(e.path))
        results.append((label, schema_name, not errors,
                        "; ".join(e.message for e in errors[:3])))

    for hid in HISTORIES:
        base_files, _ = project_history(hid)
        if "consent.json" in base_files:
            check(f"{hid} consent", base_files["consent.json"], vrp,
                  "OBDomesticVRPConsentResponse")
        check(f"{hid} payment", base_files["payment.json"], vrp,
              "OBDomesticVRPResponse")
        check(f"{hid} payment-details", base_files["payment-details.json"],
              vrp, "OBDomesticVRPDetails")

    # Event payloads: the TPP-endpoints OpenAPI's OBEvent1
    # enumerates only the resource-update event, so the revoked
    # event is validated as follows (and reported as such): every
    # required claim of OBEventNotification1 present with the
    # schema's type, and the event's subject validated in full
    # against OBEventSubject1.
    notif_schema = evn["components"]["schemas"]["OBEventNotification1"]
    subj_validator = _validator(
        evn, evn["components"]["schemas"]["OBEventSubject1"])
    for hid in ("B1", "B2", "B3"):
        _, payload = project_bank_event(HISTORIES[hid]["events"])
        problems = []
        for claim in notif_schema["required"]:
            if claim not in payload:
                problems.append(f"missing claim {claim}")
        for claim, cschema in notif_schema["properties"].items():
            if claim == "events" or claim not in payload:
                continue
            v = _validator(evn, cschema)
            problems += [f"{claim}: {e.message}"
                         for e in v.iter_errors(payload[claim])]
        subject = payload["events"][
            "urn:uk:org:openbanking:events:consent-authorization-revoked"
        ]["subject"]
        problems += [f"subject: {e.message}"
                     for e in subj_validator.iter_errors(subject)]
        results.append((f"{hid} revocation event payload",
                        "OBEventNotification1 claims + OBEventSubject1",
                        not problems, "; ".join(problems[:3])))
    return results


# --------------------------------------------------------------- evidence

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def bundle_of(base_files, extra=None):
    bundle = b""
    for name in sorted(base_files):
        data = canonical(base_files[name])
        bundle += name.encode() + b"\n" + data + b"\n"
    for name, content in sorted((extra or {}).items()):
        data = content.encode() if isinstance(content, str) \
            else canonical(content)
        bundle += name.encode() + b"\n" + data + b"\n"
    return bundle


def write_and_bundle():
    """Write each history's evidence files; return the base and
    extended bundle bytes per history, and the dashboard
    projections."""
    import shutil
    shutil.rmtree(BUILD, ignore_errors=True)
    base, extended, dashboards = {}, {}, {}
    for hid in HISTORIES:
        base_files, extra = project_history(hid)
        out = BUILD / hid
        out.mkdir(parents=True, exist_ok=True)
        for name, obj in base_files.items():
            (out / name).write_bytes(canonical(obj) + b"\n")
        for name, content in extra.items():
            data = content.encode() if isinstance(content, str) \
                else canonical(content)
            (out / name).write_bytes(data + b"\n")
        if HISTORIES[hid]["pair"] in DASHBOARD_PAIRS:
            dashboards[hid] = project_dashboards(
                HISTORIES[hid]["events"])
            (out / "dashboards.json").write_bytes(
                canonical(dashboards[hid]) + b"\n")
        base[hid] = bundle_of(base_files)
        extended[hid] = bundle_of(base_files, extra)
    return base, extended, dashboards


def sd_evidence(hid, dashboards_map):
    """Pair A-same-day's evidence at audit time: the bank's
    payment resource and payment details, plus both dashboards.
    The consent resource is excluded — the standard does not
    state what a GET returns after DELETE. Nothing is reduced:
    the bank's records are compared with their full date-times."""
    base_files, _ = project_history(hid)
    return bundle_of(
        {"payment.json": base_files["payment.json"],
         "payment-details.json": base_files["payment-details.json"]},
        {"dashboards.json": dashboards_map[hid]})


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ tests

def run_tests(base, dashboards):
    print("Tests")
    # Sensitivity: changing one timestamp must break a pair's
    # equality. B1 and B2 have identical base evidence; moving B1's
    # re-authentication from 10:20 to 10:21 must make them differ.
    # If the comparator ever reported them identical anyway, this
    # test fails the run.
    mod_events = [("reauthenticate", "10:21") if k == "reauthenticate"
                  else (k, t) for k, t in HISTORIES["B1"]["events"]]
    mod_files = {
        "consent.json": project_consent(mod_events, False),
        "payment.json": payment_resource(
            iso(event_time(mod_events, "create_payment"))),
        "payment-details.json": payment_details(
            iso(event_time(mod_events, "create_payment"))),
    }
    check("changed timestamp breaks Pair B equality",
          bundle_of(mod_files) != base["B2"])
    # A malformed date-time must be rejected: no offset, and an
    # impossible field value.
    for bad in ("2026-12-07T10:05:00", "2026-12-07T25:05:00+00:00"):
        try:
            parse_instant(bad)
            rejected = False
        except ValueError:
            rejected = True
        check(f"malformed date-time rejected ({bad})", rejected)
    # A missing mandatory field must be rejected by the validator:
    # a consent response without ConsentId is invalid.
    vrp = load_spec("vrp-openapi.json")
    broken = project_consent(HISTORIES["B1"]["events"], False)
    del broken["Data"]["ConsentId"]
    v = _validator(vrp, vrp["components"]["schemas"]
                   ["OBDomesticVRPConsentResponse"])
    check("missing mandatory field rejected (no ConsentId)",
          len(list(v.iter_errors(broken))) > 0)
    # Sensitivity of the new Pair A-same-day: a changed value that
    # breaks its equality must fail the run. Move SD2's payment
    # creation from 10:05 to 10:06 — the bank's payment resource
    # carries the full time, so the pair's evidence must differ.
    mod2 = [("create_payment", "10:06") if ev[0] == "create_payment"
            else ev for ev in HISTORIES["SD2"]["events"]]
    mod_files = {
        "payment.json": payment_resource(iso(event_time(mod2,
                                                        "create_payment"))),
        "payment-details.json": payment_details(
            iso(event_time(mod2, "create_payment"))),
    }
    mod_evidence = bundle_of(mod_files,
                             {"dashboards.json": dashboards["SD2"]})
    check("changed payment time breaks Pair A-same-day equality",
          mod_evidence != sd_evidence("SD1", dashboards))
    print()


# ------------------------------------------------------------------- main

DISTINGUISHES = ("the added record distinguishes these two "
                 "histories, if it is available, complete and "
                 "accurate")

EXPECTED_TRUTH = {  # derived by the evaluator; asserted in main
    "A1": ("P-provider", True), "A2": ("P-provider", False),
    "B1": ("P-bank", True), "B2": ("P-bank", False),
    "B1R": ("P-bank", True), "B2R": ("P-bank", False),
    "B3": ("P-bank", True),
    "SD1": ("P-provider", True), "SD2": ("P-provider", False),
    "AN1": ("P-provider", True), "AN2": ("P-provider", False),
}

SUBJECT_TYPE_AS_LISTED = \
    "http://openbanking.org.uk/rid_http://openbanking.org.uk/rty"


def main():
    results = validate_fixtures()
    print("Fixture validation against the published OpenAPI schemas "
          "(date-time format checking enabled)")
    print(f"  spec/vrp-openapi.json — "
          f"{load_spec('vrp-openapi.json')['info']['title']}")
    print(f"  spec/event-notifications-openapi.json — "
          f"{load_spec('event-notifications-openapi.json')['info']['title']}")
    all_ok = True
    for label, schema_name, ok, detail in results:
        all_ok &= ok
        print(f"  [{'VALID' if ok else 'INVALID'}] {label} vs "
              f"{schema_name}" + (f" — {detail}" if detail else ""))
    print(f"  Validator result: "
          f"{'all fixtures valid' if all_ok else 'FAILURES above'}")
    print()
    if not all_ok:
        FAILURES.append("fixture validation")

    base, extended, dashboards = write_and_bundle()
    run_tests(base, dashboards)

    print("Assertions")
    # Derived ground truth must match the expected truths.
    for hid, (prop, expected) in EXPECTED_TRUTH.items():
        events = HISTORIES[hid]["events"]
        derived = eval_p_provider(events) if prop == "P-provider" \
            else eval_p_bank(events)
        check(f"{hid}: {prop} derived {derived}", derived == expected)
    # Expected comparisons.
    check("Pair A base evidence identical", base["A1"] == base["A2"])
    check("Pair A extended evidence differs",
          extended["A1"] != extended["A2"])
    check("Pair B base evidence identical", base["B1"] == base["B2"])
    check("Pair B extended evidence differs",
          extended["B1"] != extended["B2"])
    check("Pair B (reasons kept) evidence identical",
          base["B1R"] == base["B2R"])
    # Timing check: B3's revocation event precedes the payment, yet
    # P-bank is true (asserted above) because of the 10:03
    # re-authentication.
    _, b3_payload = project_bank_event(HISTORIES["B3"]["events"])
    b3_created = event_time(HISTORIES["B3"]["events"], "create_payment")
    check("B3: revocation event toe precedes payment creation",
          b3_payload["toe"] < int(b3_created.timestamp()))
    # The event's subject_type is the value the data dictionary
    # lists.
    _, b2_payload = project_bank_event(HISTORIES["B2"]["events"])
    b2_subject = b2_payload["events"][
        "urn:uk:org:openbanking:events:consent-authorization-revoked"
    ]["subject"]
    check("event subject_type is the dictionary's listed value",
          b2_subject["subject_type"] == SUBJECT_TYPE_AS_LISTED)
    # Pair A scope: the provider's dashboard shows the cancellation
    # in A2 and not in A1 — Pair A itself concerns the bank's
    # records only.
    check("Pair A: provider dashboard shows cancellation only in A2",
          dashboards["A1"]["provider_consent_dashboard"]
          ["ConsentExpiredOrCancelledDate"] is None
          and dashboards["A2"]["provider_consent_dashboard"]
          ["ConsentExpiredOrCancelledDate"] == DATE)
    # Pair A-same-day (0.1.4): payment records plus both
    # dashboards, byte-identical with nothing reduced; the
    # consent resource is excluded (DELETE in both histories).
    check("Pair A-same-day evidence identical",
          sd_evidence("SD1", dashboards)
          == sd_evidence("SD2", dashboards))
    # Its second run: a revocation time on the provider's
    # dashboard entry distinguishes the histories.
    timed = {hid: project_dashboards_with_time(HISTORIES[hid]["events"])
             for hid in ("SD1", "SD2")}
    check("Pair A-same-day (second run) evidence differs",
          sd_evidence("SD1", timed) != sd_evidence("SD2", timed))
    # Pair A-next-day: the provider dashboard's cancelled date and
    # last-payment date differ in order between the histories.
    an1p = dashboards["AN1"]["provider_consent_dashboard"]
    an2p = dashboards["AN2"]["provider_consent_dashboard"]
    check("Pair A-next-day provider dashboards differ",
          an1p != an2p)
    check("AN1: last payment not after the cancelled date",
          an1p["DateLastPaymentWasMade"]
          <= an1p["ConsentExpiredOrCancelledDate"])
    check("AN2: cancelled date precedes the last-payment date",
          an2p["ConsentExpiredOrCancelledDate"]
          < an2p["DateLastPaymentWasMade"])
    print()

    rows = [
        ("A", "bank consent + payment + payment details",
         base["A1"] == base["A2"], "undecidable"),
        ("A (second run)", "base evidence + provider's own revocation log",
         extended["A1"] == extended["A2"],
         "evidence differs — but the added record was written by the "
         "party being audited (the provider)"),
        ("B", "bank consent + payment + payment details",
         base["B1"] == base["B2"], "undecidable"),
        ("B (second run)",
         "base evidence + bank's revocation event (signed, with toe)",
         extended["B1"] == extended["B2"], DISTINGUISHES),
        ("B (reasons kept)",
         "bank consent + payment + payment details (reason kept)",
         base["B1R"] == base["B2R"], "undecidable"),
        ("A-same-day",
         "bank payment + payment details + both dashboards "
         "(consent resource excluded)",
         sd_evidence("SD1", dashboards)
         == sd_evidence("SD2", dashboards), "not distinguished"),
        ("A-same-day (2nd run)",
         "same evidence + a revocation time on the provider's "
         "dashboard entry",
         sd_evidence("SD1", timed) == sd_evidence("SD2", timed),
         "a time would distinguish them; the guidelines require "
         "only a date"),
        ("A-next-day",
         "provider dashboard: cancelled date vs last-payment date",
         dashboards["AN1"] == dashboards["AN2"],
         "distinguished at date granularity, by a record the "
         "provider displays, for as long as it is kept"),
    ]
    print("Evidence comparison (byte for byte)")
    for hid in ("A1", "A2", "B1", "B2", "B1R", "B2R", "B3",
                "SD1", "SD2", "AN1", "AN2"):
        print(f"  {hid} base bundle sha256 {sha(base[hid])[:16]}…")
    print()
    w = (16, 56, 10)
    print(f"{'pair':<{w[0]}} {'evidence used':<{w[1]}} "
          f"{'identical':<{w[2]}} finding")
    print("-" * 118)
    for pair, ev, ident, finding in rows:
        print(f"{pair:<{w[0]}} {ev:<{w[1]}} "
              f"{'yes' if ident else 'no':<{w[2]}} {finding}")
    print()
    print("Timing check (single history B3): revoked at the bank at "
          "10:00, re-authenticated at 10:03, payment created at "
          "10:05. The revocation event's toe (10:00) precedes the "
          "payment, and P-bank is TRUE: the event alone does not "
          "decide P-bank.")
    print()
    print("Derived ground truth (from the event lists, by the "
          "evaluator):")
    for hid in HISTORIES:
        prop, _ = EXPECTED_TRUTH[hid]
        events = HISTORIES[hid]["events"]
        derived = eval_p_provider(events) if prop == "P-provider" \
            else eval_p_bank(events)
        print(f"  {hid}: {prop} is {'TRUE' if derived else 'FALSE'}")
    print()
    if FAILURES:
        print(f"RESULT: FAIL ({len(FAILURES)} failing check(s): "
              f"{', '.join(FAILURES)})")
        return 1
    print("RESULT: all expected results asserted and matched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
