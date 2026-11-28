---
name: threat-modeling
description: Write testable feature security requirements to docs/threat-models/. Use when asked to threat-model a feature, or when a feature that already has a threat model needs a rule exception or a decision on who may act on which resource, which fields reach which recipient, which limits on amounts or repetitions apply, or which steps must happen in which order.
---

# Feature threat modeling

If SEC-01 is not in your instructions, stop and tell the user.

1. If a file in `docs/threat-models/` has affected paths that cover the feature, update it instead of creating a second one.
2. Trace the data flow: who initiates the action, where authorization happens, what state changes, and who receives which data. Mark trust boundaries.
3. Settle each of these from the rules and existing requirements, or ask the user. Ask only when the answer changes the required protection.
   - Who may act on which resource?
   - Which fields reach which recipient?
   - Which limits on amounts or repetitions apply?
   - Which steps must happen in which order, and what happens if one is skipped or repeated?
4. Identify who could misuse the feature, what they could do, and the harm, including cases no rule covers.
5. If the design still needs a rule exception, record the SEC rule ID, the reason, and the code owner of the affected code who accepted the risk, as the user states them. Without a stated acceptance, follow the rule.
6. Write testable requirements in the [threat model format](FORMAT.md). Link each to its rule or misuse case. If an implementation is in progress, add the new requirement IDs to its list of applicable IDs.
