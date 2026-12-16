# Variant Catalog

Walk each dimension. Keep a variant only if the feature could plausibly behave differently for it. Skip dimensions that do not apply and say so in one line.

## Actors and access

- Anonymous, authenticated, each role (user, admin, owner, support…).
- Resource ownership: own resource, another user's, another tenant's (IDOR check).
- Session states: fresh, expired, revoked, logged out in another tab.
- Feature flag on/off; plan or entitlement tiers.

## Data and state

- Empty state (first use), one item, many items, pagination limit, exactly at limit, over limit.
- Pre-existing conflicting data (duplicate, already processed, soft-deleted, archived).
- Draft vs published vs live data (versioned content).
- Stale data: the record changed between load and submit.

## Inputs

- Valid typical values.
- Boundaries: min, max, min−1, max+1, zero, negative, empty string, whitespace only.
- Types and formats: wrong type, malformed email/phone/date, decimal separators, currency rounding.
- Text: Unicode, accents (á, ñ), emoji, RTL, very long strings, HTML/script payloads (XSS), SQL-ish strings.
- Files: allowed type, disallowed type with spoofed extension, oversized, zero-byte, many files.
- Required field omitted; extra unexpected fields (mass assignment).

## Flow and navigation

- Happy path start to finish.
- Abandon midway and return; browser back/forward; refresh mid-flow; deep link into a middle step.
- Double submit / double click; retry after failure (idempotency).
- Multi-tab or multi-device concurrent edits; two users acting on the same resource.

## Failures and dependencies

- Server validation errors and how the UI surfaces them.
- 4xx/5xx from own API; timeouts; slow network; offline then online.
- Third-party failures: payment declined, webhook delayed/duplicated/out of order, email provider down.
- Partial failure: step 2 of 3 fails — is state consistent, is the user told, can they recover?

## Side effects

- Database rows and constraints, audit logs.
- Emails/notifications sent exactly once with correct content and locale.
- Payments, refunds, inventory, quotas.
- Cache/revalidation: the change is visible where it should be, and only there.
- Analytics/tracking events fired once.

## Presentation (UI features)

- Breakpoints: mobile (~375px), tablet (~768px), desktop (≥1280px).
- Light/dark theme; reduced motion; zoom 200%.
- Keyboard-only path, focus order, screen-reader labels, error announcements.
- Loading, empty, error, success, and partial states each rendered.
- Locale/currency/timezone (e.g. es-CO vs en-US, COP formatting, DST edges).

## Non-functional (only when relevant)

- Performance budget on the main path (response time, bundle impact).
- Rate limiting and abuse paths.
- Data privacy: PII not leaked in responses, logs, URLs, or client bundles.
