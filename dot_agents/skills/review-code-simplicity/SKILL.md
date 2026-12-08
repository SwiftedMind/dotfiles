---
name: review-code-simplicity
description: Review a diff, implementation, refactor, subsystem, or architecture for behavior-preserving simplification. Use when the user asks for a simplicity, KISS, elegance, readability, linearity, or over-engineering review; wants fewer unnecessary abstractions, guards, helpers, layers, states, or compatibility paths; or requests a dedicated reduction pass after correctness review.
---

# Review Code Simplicity

Find the smallest coherent design that preserves the required behavior.
Optimize for reasoning cost, not raw line count. Prefer direct, linear code and
clear ownership. Some local repetition is better than indirection that makes the
flow harder to follow.

## Scope and authority

Recover the intended contract from the request, repository guidance,
specification, tests, affected callers, and established conventions. Treat
correctness, data integrity, concurrency safety, external boundaries, and
required compatibility as constraints.

For a diff review, report complexity introduced or materially worsened by the
change. For an architecture audit, include existing problems within the stated
scope.

A review authorizes relevant read-only inspection and non-destructive checks.
Do not edit code unless the user asks for implementation.

## What to look for

Use these as judgment lenses, not a mandatory workflow:

- State or ownership that is duplicated, mirrored, or manually synchronized
  when one authoritative value would suffice.
- Normal control flow obscured by pass-through layers, scattered lifecycle
  handling, or abstractions that own no meaningful invariant or boundary.
- Guards, fallbacks, compatibility paths, or extension points without a
  reachable requirement.
- Domain knowledge duplicated in places that must stay synchronized.
- A broad change surface where a smaller coherent design meets the same
  contract.

Prefer an abstraction only when it reduces the concepts a reader must hold or
owns a real invariant, policy, lifecycle, algorithm, or external boundary.
Recommend reuse only when ownership, ordering, errors, cancellation, cleanup,
and side effects genuinely match. Preserve readable repetition when sharing
would hide the main flow or couple different contracts.

Do not simplify away complexity required for atomicity, rollback, concurrency,
cancellation, persistence, compatibility, security, user data, or unreliable
external systems.

## Evidence bar

Report a simplification only when the existing burden is concrete, the smaller
shape is precise, and available evidence supports behavior preservation. The
benefit must materially reduce reading, synchronization, or maintenance cost.
Omit speculative rewrites, style preferences, line-count wins without reasoning
benefit, and cases where the proposed abstraction is harder to understand than
the code it replaces.

## Output

Follow the user's requested review format. Otherwise return at most five
findings, ranked by leverage. For each, identify:

- The location and concrete burden.
- The simpler design.
- Why required behavior remains intact.
- The smallest safe change.

Prefer one meaningful simplification over several micro-cleanups. If no
candidate clears the evidence bar, say:

`No material simplification opportunities.`
