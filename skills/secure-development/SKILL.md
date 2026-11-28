---
name: secure-development
description: Apply security rules when implementing features, fixes, or configuration changes that affect application behavior.
---

# Secure development

The security rules are in your instructions. If they are missing, stop and tell the user.

## Before the first edit

1. Identify the caller, the data or state affected, and who receives the result.
2. Settle a needed rule exception or an open decision on permissions, data sharing, limits on amounts or repetitions, or step order with the user. Use `threat-modeling` for that only if the user asks for it or the feature already has a threat model.
3. List the applicable SEC rule and requirement IDs. If none apply, say so and finish here.
4. Find where each rule or requirement is enforced. Apply it on every affected path, including reports and background jobs.

## Before completion

5. Verify each required outcome in code, configuration, or tests. For behavior changes, test the allowed case. Include misuse tests wherever a rule or feature requirement calls for them. Run the security checks the repository configures.
6. Run `security-code-review` on the final diff and fix its findings.
7. Report how each listed ID is met and what remains open.
