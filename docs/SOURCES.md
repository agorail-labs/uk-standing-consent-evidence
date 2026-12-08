# Sources

Every statement the README makes about the UK Open Banking
Standard, with its document, version, section or requirement
number, address, and the quoted sentence. All documents are the
publisher's (Open Banking Limited), read at these addresses.
Absence findings — where the README says something is not stated
or not required — are marked as such; there is no sentence to
quote for an absence.

## Variable Recurring Payments API Profile

Document: Variable Recurring Payments API Profile, v4.0.1.
Address: https://openbankinguk.github.io/read-write-api-site3/v4.0.1/profiles/vrp-profile

| statement used | section | quoted sentence |
|---|---|---|
| The provider must cease initiating after a revocation at the provider | Consent Revocation | "The TPP must cease to initiate any future payment orders or Funds Confirmations using the VRP Consent." |
| The provider must call DELETE on the consent | Consent Revocation | "The TPP must call the DELETE operation on the VRP Consent resource to indicate to the ASPSP that the PSU has revoked consent." |
| The bank must fail future payment orders after a revocation at the bank | Consent Revocation | "The ASPSP must fail any future payment order request using the ConsentId." |
| The bank must revoke the provider's access | Consent Revocation | "The ASPSP must take the necessary action to revoke access e.g. by revoking/expiring the access token provided to the PISP." |
| On revocation at the bank the consent status becomes CANC | Consent Revocation | "The status of the domestic-vrp-consents resource must be changed to `CANC` and the PISP must be allowed to request PSU to re-authenticate the same domestic-vrp-consents resource." |
| On re-authentication the status returns to AUTH | Consent Revocation | "The ASPSP must also change the status of the consent back to `AUTH` which means Authorised." |
| The bank must make a revocation notification available | Consent Revocation | "The ASPSP must make a Notification Event available for the TPP to poll/deliver Real Time Event Notification for the event - `consent-access-revoked`." |
| The bank must inform the provider of a cancellation at the bank | Event Notifications | "In the situation that a VRP Consent is cancelled by a PSU at the ASPSP, the ASPSP must inform the PISP through an event notification about the cancellation." |

## Domestic VRPs

Document: Domestic VRPs, v4.0.1.
Address: https://openbankinguk.github.io/read-write-api-site3/v4.0.1/resources-and-data-models/vrp/domestic-vrps

| statement used | section | quoted sentence |
|---|---|---|
| A payment may be created only against an authorised consent | POST /domestic-vrps | "A `domestic-vrps` can only be created if its corresponding `domestic-vrp-consents` resource has the Status of `AUTH`." |

## Domestic VRP Consents

Document: Domestic VRP Consents, v4.0.1.
Address: https://openbankinguk.github.io/read-write-api-site3/v4.0.1/resources-and-data-models/vrp/domestic-vrp-consents

| statement used | section | note |
|---|---|---|
| The standard does not state what a GET returns after DELETE | DELETE /domestic-vrp-consents/{ConsentId} | Absence: the DELETE operation is specified with a 204 response; no statement of what a subsequent GET on the resource returns was found. |

## Published OpenAPI schemas

Document: OBL VRP Profile (OpenAPI), v4.0.1 — `spec/vrp-openapi.json`
in this package, copied verbatim (provenance in the README).

| statement used | schema | quoted content |
|---|---|---|
| A StatusReason entry carries a code, a description and a path, and no date or time | OBStatusReason | The schema's properties are exactly `StatusReasonCode`, `StatusReasonDescription` and `Path`. |
| The consent and payment resources carry creation and status-update date-times | OBDomesticVRPConsentResponse; OBDomesticVRPResponse | Both schemas include `CreationDateTime` (1..1) and `StatusUpdateDateTime`. |

## Status-reason codeset

Document: OBExternalStatusReason1Code, in OB_Internal_Codeset.csv,
OpenBankingUK/External_Internal_CodeSets.
Address: https://raw.githubusercontent.com/OpenBankingUK/External_Internal_CodeSets/main/OB_Internal_Codeset.csv

| statement used | quoted content |
|---|---|
| A permitted code exists for cancellation by the customer | Code `CUST`, name "RequestedByCustomer", definition "Cancellation requested by the Debtor". |

## Event Notifications

Document: Event Notifications, v4.0.
Address: https://openbankinguk.github.io/read-write-api-site3/v4.0/resources-and-data-models/event-notifications/event-notifications.html

| statement used | section | quoted sentence |
|---|---|---|
| The value listed for subject_type | Data Dictionary, OBEventSubject1 | "\| subject_type \| 1..1 \| OBEventSubject1/subject_type \| Subject type for the updated resource. \| Max128Text \| http://openbanking.org.uk/rid_http://openbanking.org.uk/rty \|" |
| The revoked event's subject is optional | Data Dictionary, OBEventConsentAuthorizationRevoked1 | "\| subject \| 0..1 \| `urn:uk:org:openbanking:events:consent-authorization-revoked/subject` \| The subject of the event. \| OBEventSubject1 \|" |
| The revoked event has a reason field | Data Dictionary, OBEventConsentAuthorizationRevoked1 | "\| reason \| 0..1 \| `urn:uk:org:openbanking:events:consent-authorization-revoked/reason` \| Reason for the Consent Authorization Revoked event. \| OBExternalEventConsentAuthorizationRevokedReason1Code \|" |
| The subject must be populated if no resource-update event accompanies it | Notes, OBEventConsentAuthorizationRevoked1 | "The subject claim **must** be populated if the Event Notification does not include a `urn:uk:org:openbanking:events:resource-update` event." |
| The notification carries the time of the event | Data Dictionary, OBEventNotification2 | "\| toe \| 1..1 \| OBEventNotification2/toe \| Time of Event. \| xs:int \|" |
| Resource links must cover all supported versions | Notes, OBEventSubject1 | "The array of resource links (`http://openbanking.org.uk/rlk`) **must** contain links to all supported versions of the resource." |
| A resource-type value is fixed only for the account-access event, not for a VRP consent | Notes, OBEventAccountAccessConsentLinkedAccountUpdate1 | "The http://openbanking.org.uk/rty claim **must** be populated with "account-access-consent"." No value for a VRP consent is stated anywhere in the dictionary (absence). |
| Real-time delivery is an optional endpoint for the bank | Endpoints | "\| event-notification \| POST \| POST /event-notifications \| Optional \|" |

## Event delivery and retention profiles

Documents: Event Notification API Profile, v4.0
(https://openbankinguk.github.io/read-write-api-site3/v4.0/profiles/event-notification-api-profile.html);
Aggregated Polling API Profile, v4.0
(https://openbankinguk.github.io/read-write-api-site3/v4.0/profiles/aggregated-polling-api-profile.html).

| statement used | section | quoted sentence |
|---|---|---|
| Banks may evict acknowledged notifications; retention rests with the provider | Aggregated Polling API Profile, Acknowledgement by the TPP | "ASPSPs can evict positively acknowledged event notifications from their stores. It is implicit that TPPs are responsible for retaining a record of event notifications appropriate to their needs once positively acknowledged." |
| Delivery mechanisms are optional or conditional | Event Notification API Profile; Aggregated Polling API Profile | Real-time notification is described as optional for ASPSPs, and the aggregated-polling endpoint (POST /events) is tabled "Optional" for ASPSPs; receipt depends on the provider subscribing and, for push delivery, having provided a callback URL. (Finding stated in those terms; the VRP profile's own duty is quoted above.) |
| No retention period for notifications is stated | both profiles | Absence: no retention period was found in either profile. |

## Customer Experience Guidelines — dashboards

Documents: Customer Experience Guidelines, v4.0.1 (pages headed
latest version, published 18 Mar 2026), Open Banking Limited.
Addresses:
"PIS VRP Access Dashboard" —
https://standards.openbanking.org.uk/customer-experience-guidelines/dashboards/pis-vrp-access-dashboard-revocation/latest/
"PIS VRP Consent Dashboard" —
https://standards.openbanking.org.uk/customer-experience-guidelines/dashboards/vrp-consent-dashboard-revocation/latest/
"PSU Notifications" —
https://standards.openbanking.org.uk/customer-experience-guidelines/dashboards/psu-notifications/latest/
Each numbered block's checklist reference is given as printed on
the page.

| statement used | page, section, checklist | quoted sentence |
|---|---|---|
| The bank must provide a history of old connections, including consents cancelled at the provider | PIS VRP Access Dashboard, Principle 2, item 7, 10e | "ASPSPs **must** provide a history of old connections. This should include VRP access that has been cancelled (revoked) at the ASPSP, consent that has been cancelled (revoked) at the PISP and consent that has expired." |
| The bank must make historic accesses available with consent parameters | PIS VRP Access Dashboard, Access History, item 1, 10e | "ASPSPs **must** make all the historic VRP accesses (cancelled or expired) available to the PSU with details of consent parameters." |
| The bank history detail set | PIS VRP Access Dashboard, Access History, item 2, 10d | "ASPSPs **must** make available all the details of the consent — Consent granted; Consent expired/cancelled date; Ability to expand consent parameters; Ability to expand consent from an account and to account details; Consent status (Expired/Cancelled)." |
| The bank's three status flags | PIS VRP Access Dashboard, Principle 2, item 5, 10d | "ASPSPs **must** use just three status flags "Active" or "Cancelled" or "Expired"." |
| The provider must list cancelled or expired consents | PIS VRP Consent Dashboard, Principle 2, item 8, 9e | "PISPs **must** make available a list of consents that have been cancelled or expired so that the PSU has a record of old consents." |
| The provider history must include parameters and the payments initiated | PIS VRP Consent Dashboard, Consent history, item 1, 9e | "PISPs **must** make available all the cancelled or expired consent including details of consent parameters and a list of all payments initiated under the history of consents." |
| The provider history detail set | PIS VRP Consent Dashboard, Consent history, item 2, 9d | "PISPs **must** make all the details of the consent available: Consent granted; Consent expired/cancelled date; Ability to expand consent parameters (payment rules); Ability to expand from an account and to account details; Consent status (Expired/Cancelled)." |
| The provider home page must show the last payment date and total paid | PIS VRP Consent Dashboard, Principle 2, item 2, 9d | "As a minimum, PISPs must show on the Consent Dashboard Home Page: … Date Last Payment was made … Total paid till to date …" |
| After re-authentication the status is marked back to Authorised | PIS VRP Consent Dashboard, Re-authentication of access, item 6, 17d | "then the ASPSP **must** mark the status back to 'Authorised' after successful authentication by the PSU." |
| No retention period for dashboard history; duration is the firm's choice | both dashboard pages, note to Access History item 1 (10e) / Consent history item 1 (9e) | "Note: The duration of how long this is available on the Dashboard is in the competitive space of the ASPSP." / "…of the PISP." |
| Notifications are not mandated | PSU Notifications, Overview | "We have purposefully not mandated the use of notifications as it is not possible to dictate to participants how to communicate with their customers." |
| Confirmation of a revocation at the bank is recommended, not mandated | PSU Notifications, section A, item 1 | "ASPSP **should** confirm to the PSU that access to the account(s) has been cancelled." |
| No time of revocation is required on any dashboard | both dashboard pages | Absence: the history detail sets above require dates ("Consent expired/cancelled date"); no requirement to show a time was found on the pages listed. |

## Licence

Document: Open Licence page, Open Banking Limited.
Address: https://www.openbanking.org.uk/open-licence

| statement used | quoted sentence |
|---|---|
| The specifications are subject to the publisher's MIT licence | "Unless otherwise stated, all specifications and downloadable reference applications are subject to this MIT Open Licence." The full copyright and permission text is reproduced in `THIRD-PARTY-NOTICES.md` and `spec/LICENCE`. |

## Provider documentation and the SPAA rulebook (added in 0.1.6)

The statements in `docs/PRACTICE.md`, with their documents and
addresses. These documents are not the publisher's: they are
each provider's own public developer documentation, and the
European Payments Council's SPAA scheme rulebook. All read
8 December 2026. Absence findings are marked as such; there is
no sentence to quote for an absence.

### TrueLayer

Documents: "Get mandate", API reference —
https://docs.truelayer.com/reference/get-mandate.md ;
"Mandate webhooks" —
https://docs.truelayer.com/docs/mandate-webhooks.md ;
"Payments API webhook reference" —
https://docs.truelayer.com/docs/payments-api-webhook-reference.md ;
 "Revoke a payment mandate" —
https://docs.truelayer.com/docs/revoke-a-payment-mandate.md ;
"Direct debits" —
https://docs.truelayer.com/docs/direct-debits.md

| statement used | quoted sentence |
|---|---|
| The revoked mandate carries a revocation time | `revoked_at` — "The date and time the mandate was revoked at." (Get mandate, revoked schema) |
| The source of the revocation is recorded, with two values | `revocation_source` — "An enum identifying who revoked the mandate. Can be one of `"client"`, `"provider"`" (Mandate webhooks) |
| The field is described in the direct debits guide as an addition for direct debits | "For direct debits, we've added a new `revocation_source` field to the webhook, which tells you whether you (`client`)or the bank (`provider`) have revoked the mandate." (Direct debits, `mandate_revoked` webhook) |
| A revoked VRP mandate carries the field in the mandate reference | The schema `GetVRPMandateRevokedWithUserDetails` lists `revocation_source` among its required fields, and is a member of the `oneOf` lists of both `GetSweepingMandate` ("Sweeping VRP mandate") and `GetCommercialMandate` ("Commercial VRP mandate"); the field's schema `RevocationSource` is described as "Source for the revocation", with enum values "client" and "provider" (Get mandate) |
| The signature header's name in the reference | The `WebhookSignatureHeader` parameter is named "Tl-Signature": "A JWS with detached content, verifiable with our public key." (Get mandate, OpenAPI components). The webhook reference guide writes the header as `TL-Signature`. |
| The revocation event and its time field | "You receive the `mandate_revoked` when you or a banking provider [revoke a mandate]."; `revoked_at` — "An RFC-3339 timestamp of when the mandate was revoked" (Mandate webhooks) |
| Webhooks are signed | Header `TL-Signature` — "JSON web signature with a detached payload" (Payments API webhook reference) |
| No history of status changes; no retention period | Absence: no endpoint returning a history of status changes, and no retention period, was found in the pages listed. |

### Tink

Documents: "Initiate your first Sweeping Variable Recurring
Payment" —
https://docs.tink.com/resources/payments/variable-recurring-payments/initiate-your-first-sweeping-variable-recurring-payment ;
"Sweeping VRP mandate statuses" —
https://docs.tink.com/resources/payments/variable-recurring-payments/vrp-mandate-statuses
(Production documentation site, docs.tink.com; the same guide
content was confirmed there on 8 December 2026.)

| statement used | quoted content |
|---|---|
| The consent object carries a revocation time | Step 10 example consent object, `"state": "REVOKED"`: `"revokedAt": "2022-12-24T09:41:20.367Z"` |
| A successful revocation moves the mandate to REVOKED | "When the revocation of a mandate is successful, the mandate status transition to REVOKED." |
| No source field; no revocation event; no history; no retention period | Absence: no field recording who revoked, no webhook documentation, no status-change history and no retention period was found in the pages listed. (The guide's only retention text concerns the permanent user, not a mandate.) |

### GoCardless

Documents: "Mandate — API Reference" —
https://docs.gocardless.com/docs/api-reference/mandate ;
"Mandate Events" —
https://docs.gocardless.com/docs/collect-payments/events-and-webhooks/mandate-events ;
"Event — API Reference" —
https://docs.gocardless.com/docs/api-reference/event ;
"Stay Up to Date with Webhooks" —
https://docs.gocardless.com/docs/getting-started/stay-up-to-date-with-webhooks

| statement used | quoted sentence |
|---|---|
| No revocation time on the mandate object | Absence: the object's timestamps are `created_at` ("Fixed timestamp, recording when this resource was created."), `verified_at` and `next_possible_charge_date`; no cancelled-at or revoked-at field was found. |
| The source of a cancellation is recorded on the event | `details.origin` — "Who initiated the event. One of: `bank`: this event was triggered by a report from the banks; `gocardless`: this event was performed by GoCardless automatically; `api`: this event was triggered by an API endpoint; `customer`: this event was triggered by a Customer; `payer`: this event was triggered by a Payer" (Event — API Reference); "Mandates can be cancelled by the customer via their bank, by you via the API, or by GoCardless." (Mandate Events) |
| Mandate events are webhooks, with an event creation time | "Mandate events are webhook notifications that GoCardless sends whenever a mandate's status changes." (Mandate Events); event `created_at` — "Fixed timestamp, recording when this resource was created." (Event — API Reference) |
| Webhooks are signed | "The first step when you receive a webhook is to check its signature — this ensures it's genuinely from GoCardless and hasn't been forged" (Stay Up to Date with Webhooks; header `Webhook-Signature`) |
| A history of a mandate's events is retrievable | `GET /events`, `mandate` filter: "If specified, this endpoint will return all events for the given mandate." (Event — API Reference) |
| No retention period | Absence: no retention period was found in the pages listed. |

| Basis for the "mandates generally" prefix in PRACTICE.md | The mandate resource covers VRP mandate types — `mandate_type` possible values include `vrp_commercial` and `vrp_sweeping`, and `consent_parameters` is "(Optional) Payto and VRP Scheme specific information" (Mandate — API Reference) — but the Mandate Events and Event pages do not treat VRP mandates separately: no VRP-specific statement about mandate events or `details.origin` was found in them. |

### Token.io

Documents: "Token Open Banking API — Variable Recurring
Payments" — https://reference.token.io/tag/Variable-Recurring-Payments/ ;
"Webhooks" —
https://docs.token.io/products/tpp/integration-considerations/webhooks
(Token.io's main documentation. The same content was first
read on a partner-branded copy under
developer.token.io/talkremit_rest_api_doc/; the quotations and
the address were replaced with the main documentation's,
verified there on 8 December 2026: the page lists
`VRP_CONSENT_STATUS_CHANGED` among its webhook types, its
Variable Recurring Payment consent example carries the
envelope field `createdAtMs` and a `vrpConsentStatusChanged`
object, and its examples carry a `token-signature` header.)

| statement used | quoted sentence |
|---|---|
| The consent-status webhook | "When configured, Token.io webhooks notify you when the status changes for the following:" (the list includes Variable Recurring Payment Initiation and Variable Recurring Payment Consent Setup; event type `VRP_CONSENT_STATUS_CHANGED`) |
| No revocation time; no source; no described signing scheme; no history; no retention period | Absence: the consent carries `createdDateTime` and `updatedDateTime`, neither identified as a revocation time; the webhook envelope's `createdAtMs` is the event's creation time and the payload carries no revocation time; no source field was found; a `token-signature` header appears in the examples but the signing scheme is not described on the page read; no status-change history and no retention period was found. |

### Yapily

Documents: "Understanding Consents" —
https://docs.yapily.com/concepts/consent-lifecycle ;
"Get Sweeping VRP Consent Details" —
https://docs.yapily.com/api-reference/variable-recurring-payments/get-sweeping-vrp-consent-details

| statement used | quoted sentence |
|---|---|
| The REVOKED status is defined as revocation at the bank | `REVOKED` — "User revoked consent directly at their bank" (Understanding Consents) |
| No revocation time; no per-record source field; no VRP consent-revoked event; no history; no retention period | Absence: the consent example carries `createdAt` and `authorizedAt` and no revocation time; no per-record source field was found; no VRP consent-revoked webhook event type was found in Yapily's own documentation read; no status-change history and no retention period was found. |

### Plaid (UK)

Documents: "API - Payment Initiation (Europe)" —
https://plaid.com/docs/api/products/payment-initiation/ ;
"Managing Consent" —
https://plaid.com/docs/payment-initiation/variable-recurring-payments/managing-consent/ ;
"API - Webhook verification" —
https://plaid.com/docs/api/webhooks/webhook-verification/

| statement used | quoted sentence |
|---|---|
| The consent-status webhook and its time field | `CONSENT_STATUS_UPDATE` — "Fired when the status of a payment consent has changed."; `timestamp` — "The timestamp of the update, in ISO 8601 format" (API - Payment Initiation (Europe)) |
| Webhooks are signed | "Plaid signs all outgoing webhooks so that you can verify the authenticity of any incoming webhooks to your application. A message signature is included in the `Plaid-Verification` header" (API - Webhook verification) |
| No revocation time on the consent; no source field; no history; no retention period | Absence: the consent response carries `created_at` ("Consent creation timestamp, in ISO 8601 format.") and no revocation time or source field; no status-change history and no retention period was found. |

### SPAA scheme rulebook

Document: SEPA Payment Account Access (SPAA) Scheme Rulebook,
EPC012-22, version 1.1, date issued 26 June 2023, date
effective 30 November 2023. European Payments Council.
Address: https://www.europeanpaymentscouncil.eu/sites/default/files/kb/file/2023-06/EPC012-22%20v1.1%20SEPA%20Payment%20Account%20Access%20Scheme%20Rulebook.pdf

| statement used | section | quoted sentence |
|---|---|---|
| No revocation of a consent exists in the rulebook | whole document | Absence: the words "revoke" and "revocation" do not occur in the rulebook. |
| A cancellation request for a dynamic recurring payment carries only the request reference | §2.1.2.3.2, DS-20 | "AT-A010 Reference of the payment initiation request (API resource ID contained that would be implicitly provided by the API call) (M)" — the dataset's only attribute. |
| The effect of cancelling a dynamic recurring payment | §2.1.2.3.2, DS-20 remark | "The cancellation of a dynamic recurring payment does not cancel the previously executed transactions. It just stops the recurring payment automation on the Asset Holder's side, avoiding the execution of further transactions." |
| Version 1.1 is the latest version found | Absence: the EPC's call for change requests for v1.1 anticipated a version 2.0 by end of 2024; no published later version was found on the publisher's site on 8 December 2026. |
