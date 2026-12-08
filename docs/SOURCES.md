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
