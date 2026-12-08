# What providers' public documentation says about revocation records

The UK Open Banking Standard's guidelines require a
cancellation date on the customer dashboards and no time. This
note records what the public developer documentation of
providers of UK variable recurring payments says they record
about a revocation. It was read on 8 December 2026. It
describes documentation, not behaviour. 'Not found' means not
found in the pages read, not that a provider does not hold the
information. No provider's documentation states whose clock a
recorded time comes from.

| provider | revocation time on the mandate or consent object | source of the revocation recorded | revocation event: time field and signing | history of status changes retrievable | retention period stated | pages |
|---|---|---|---|---|---|---|
| TrueLayer | `revoked_at` — "The date and time the mandate was revoked at." | `revocation_source` — "An enum identifying who revoked the mandate. Can be one of `"client"`, `"provider"`" (so listed on the "Mandate webhooks" page for the `mandate_revoked` webhook, without limiting it to one mandate type). TrueLayer's direct debits guide describes the field as an addition for direct debits: "For direct debits, we've added a new `revocation_source` field to the webhook, which tells you whether you (`client`)or the bank (`provider`) have revoked the mandate." In the mandate reference, the revoked VRP schema `GetVRPMandateRevokedWithUserDetails` — a member of both the sweeping and the commercial VRP mandate schemas — lists `revocation_source` among its required fields; its schema, `RevocationSource`, is described as "Source for the revocation". | `mandate_revoked` — "You receive the `mandate_revoked` when you or a banking provider [revoke a mandate]." Time field `revoked_at` — "An RFC-3339 timestamp of when the mandate was revoked". Signed: header `Tl-Signature` — "JSON web signature with a detached payload" | not found | not found | https://docs.truelayer.com/reference/get-mandate.md ; https://docs.truelayer.com/docs/mandate-webhooks.md ; https://docs.truelayer.com/docs/payments-api-webhook-reference.md ; https://docs.truelayer.com/docs/revoke-a-payment-mandate.md ; https://docs.truelayer.com/docs/direct-debits.md |
| Tink | `revokedAt` — in the revoke step's example consent object: `"revokedAt": "2022-12-24T09:41:20.367Z"`, in an object whose `"state"` is `"REVOKED"` | not found | not found | not found | not found | https://docs.tink.com/resources/payments/variable-recurring-payments/initiate-your-first-sweeping-variable-recurring-payment ; https://docs.tink.com/resources/payments/variable-recurring-payments/vrp-mandate-statuses |
| GoCardless | For mandates generally; the pages read do not treat VRP mandates separately: not found | For mandates generally; the pages read do not treat VRP mandates separately: Event field `details.origin` — "Who initiated the event. One of: `bank`: this event was triggered by a report from the banks; `gocardless`: this event was performed by GoCardless automatically; `api`: this event was triggered by an API endpoint; `customer`: this event was triggered by a Customer; `payer`: this event was triggered by a Payer". And: "Mandates can be cancelled by the customer via their bank, by you via the API, or by GoCardless." | For mandates generally; the pages read do not treat VRP mandates separately: "Mandate events are webhook notifications that GoCardless sends whenever a mandate's status changes." Time field `created_at` (of the event) — "Fixed timestamp, recording when this resource was created." Signed: header `Webhook-Signature` — "The first step when you receive a webhook is to check its signature — this ensures it's genuinely from GoCardless and hasn't been forged" | For mandates generally; the pages read do not treat VRP mandates separately: Yes — `GET /events` filtered by mandate: "If specified, this endpoint will return all events for the given mandate." | For mandates generally; the pages read do not treat VRP mandates separately: not found | https://docs.gocardless.com/docs/api-reference/mandate ; https://docs.gocardless.com/docs/collect-payments/events-and-webhooks/mandate-events ; https://docs.gocardless.com/docs/api-reference/event ; https://docs.gocardless.com/docs/getting-started/stay-up-to-date-with-webhooks |
| Token.io | not found | not found | `VRP_CONSENT_STATUS_CHANGED` — "When configured, Token.io webhooks notify you when the status changes for the following:" (the list includes Variable Recurring Payment Initiation and Variable Recurring Payment Consent Setup) Time field: the envelope's `createdAtMs`, the event's creation time; the payload carries no revocation time. Signing: a `token-signature` header appears in the examples; a description of the signing scheme was not found on the page read | not found | not found | https://reference.token.io/tag/Variable-Recurring-Payments/ ; https://docs.token.io/products/tpp/integration-considerations/webhooks |
| Yapily | not found | No per-record field found; the status itself is defined as `REVOKED` — "User revoked consent directly at their bank" | not found | not found | not found | https://docs.yapily.com/concepts/consent-lifecycle ; https://docs.yapily.com/api-reference/variable-recurring-payments/get-sweeping-vrp-consent-details |
| Plaid (UK) | not found | not found | `CONSENT_STATUS_UPDATE` — "Fired when the status of a payment consent has changed." Time field `timestamp` — "The timestamp of the update, in ISO 8601 format". Signed: "Plaid signs all outgoing webhooks so that you can verify the authenticity of any incoming webhooks to your application. A message signature is included in the `Plaid-Verification` header" | not found | not found | https://plaid.com/docs/api/products/payment-initiation/ ; https://plaid.com/docs/payment-initiation/variable-recurring-payments/managing-consent/ ; https://plaid.com/docs/api/webhooks/webhook-verification/ |

For comparison, the SEPA Payment Account Access (SPAA) scheme
rulebook — EPC012-22, version 1.1, issued 26 June 2023,
effective 30 November 2023, the latest version found on the publisher's site on 8 December 2026 — contains no revocation of a
consent at all: the words "revoke" and "revocation" do not
occur in it. Its cancellation dataset for dynamic recurring
payments, DS-20, carries a single attribute, "AT-A010
Reference of the payment initiation request (API resource ID
contained that would be implicitly provided by the API call)
(M)" — no time, no reason, no actor. On the effect of a
cancellation it says: "The cancellation of a dynamic recurring
payment does not cancel the previously executed transactions.
It just stops the recurring payment automation on the Asset
Holder's side, avoiding the execution of further transactions."
