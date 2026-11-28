# Threat model format

```markdown
# <Feature>

Affected paths:
- `src/billing/vouchers/**`
- `jobs/voucher_expiry.py`

## Data flow

<Initiator, authorization point, changed state, recipients, trust boundaries>

## Decisions

- <SEC rule ID>: <deviation and reason>. Accepted by <name>, code owner.

## Requirements

- VOUCHER-01 Single redemption. Source: misuse case "customer redeems a voucher twice". Accepted when: redeeming a voucher twice produces exactly one credit.
```

- Affected paths are repository-relative globs. Later sessions match them against the files they change or plan to change, so update them when code moves.
- Requirement IDs start with a feature prefix and are never reused.
- A source is a SEC rule ID or a misuse case.
- "Accepted when" names a result that a test or reviewer can observe.
- Only a code owner of `docs/threat-models/` accepts a decision. The pull request that adds or changes one needs their review.
- Omit Decisions when there are none.
