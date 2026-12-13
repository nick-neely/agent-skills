---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
metadata:
  requires: implementation-proof
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Before starting a ticket, verify that its blocking tickets are complete, their required changes are on your starting branch, and any recorded other prerequisites have cleared. Use the verification source on the ticket. If a prerequisite is outstanding or unverified, report what needs to clear and stop before editing.

For one standalone ticket, automatically pass permission to consider self-review to the method below. It decides from the final diff and observed results. Require full review for every other request.

Note the current commit, then call the Skill tool with "implementation-proof" and follow it for this ticket, comparing against that commit. If that skill is not installed, say so and stop.

Ask the user everything its first step leaves open in one stop, before editing. With nothing open, go straight on.

Commit your work to the current branch, or to each layer's branch for a stack, and close with the method's report. Pushing and pull requests wait for the user to ask.
