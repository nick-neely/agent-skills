---
name: to-tickets
description: Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker (edges as text in one file per ticket locally, or native blocking links on a real tracker).
disable-model-invocation: true
metadata:
  uses: implement implement-spec mattpocock/skills@setup-matt-pocock-skills
---

# To Tickets

Break a plan, spec, or conversation into a set of **tickets**: tracer-bullet vertical slices, each declaring the tickets that **block** it.

The issue tracker and triage label vocabulary should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

## Process

### 1. Gather context

Work from whatever is already in the conversation context. If the user passes a reference (a spec path, an issue number or URL) as an argument, fetch it and read its full body and comments.

For a refresh of an existing breakdown, locate its published tickets and go directly to step 6.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Ticket titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft vertical slices

Break the work into **tracer bullet** tickets.

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path through every layer (schema, API, UI, tests): vertical, NOT a horizontal slice of one layer
- A completed slice is demoable or verifiable on its own
- Each slice is sized to fit in a single fresh context window
- Any prefactoring should be done first

</vertical-slice-rules>

Give each ticket its **blocking edges**: the other tickets that must complete before it can start. A ticket can start once all its prerequisites have cleared.

Identify any human decision or external prerequisite that also gates a ticket. Include it in the proposed breakdown and record it on the dependent ticket with how to verify that it cleared.

**Wide refactors are the exception to vertical slicing.** A **wide refactor** is one mechanical change (rename a column, retype a shared symbol) whose **blast radius** fans across the whole codebase, so a single edit breaks thousands of call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as **expand–contract**. First expand: add the new form beside the old so nothing breaks. Then migrate the call sites over in batches sized by blast radius (per package, per directory), each batch its own ticket blocked by the expand, keeping CI green batch to batch because the old form still exists. Finally contract: delete the old form once no caller remains, in a ticket blocked by every migrate batch. When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each ticket, show:

- **Title**: short descriptive name
- **Blocked by**: which other tickets (if any) must complete first
- **What it delivers**: the end-to-end behaviour this ticket makes work

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the blocking edges correct: does each ticket only depend on tickets that genuinely gate it?
- Should any tickets be merged or split further?

Iterate until the user approves the breakdown.

### 5. Publish the tickets to the configured tracker

Publish the approved tickets. **How** depends on the tracker `/setup-matt-pocock-skills` configured; the tickets are the same either way, only the shape of the blocking edges changes:

- **Local files** → write one file per ticket under `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order (blockers first). Each file's "Blocked by" lists the numbers/titles it depends on. Use the per-ticket file template below: one ticket per file, never a single combined file.
- **A real issue tracker (GitHub, Linear, …)** → publish one issue per ticket in dependency order (blockers first) so each ticket's blocking edges can reference real identifiers. Use the platform's native blocking relationship where it has one; otherwise set each ticket's "Blocked by" to the blocking issues. Apply the `ready-for-agent` triage label unless instructed otherwise; the tickets are agent-grabbable by construction.

If the source was an existing parent issue and the tracker supports native sub-issues, create every ticket with that native relationship using the tracker doc's operation and omit the `## Parent` body section. The native relationship is the single source of truth. If the tracker has no native sub-issues, include the `## Parent` section instead.

<local-ticket-template>

# <NN>: <Ticket title>

**What to build:** the end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

**Blocked by:** the numbers/titles of the tickets that gate this one, or "No blocking tickets".

**Other prerequisites:** any human decision or external gate and how to verify it cleared. Omit when empty.

**Status:** ready-for-agent

- [ ] Acceptance criterion 1
- [ ] Acceptance criterion 2

</local-ticket-template>

<issue-template>

## Parent

A reference to the parent issue on a tracker without native sub-issues. Otherwise omit this section.

## What to build

The end-to-end behaviour this ticket makes work, from the user's perspective, not layer-by-layer implementation.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Blocked by

- A reference to each blocking ticket, or "No blocking tickets". Omit this section when blockers were set as native edges.

## Other prerequisites

Any human decision or external gate and how to verify it cleared. Omit when empty.

</issue-template>

In either form, avoid specific file paths or code snippets: they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

### 6. Publish the dependency map

Once the tickets have real identifiers, add a **What to start, and what waits** section to the parent spec or issue. For a breakdown without a parent, use `.scratch/<feature-slug>/README.md` and give its path in the handoff. When the breakdown changes or the user asks for a refresh, update the existing section in place. Preserve the surrounding content and the parent issue's lifecycle state.

- Read back the published tickets, their direct blockers and their current states. Include earlier tickets in the same breakdown and any outside prerequisite that gates the work. Resolve missing or contradictory edges against the approved breakdown before calling a ticket ready. Flag cycles for correction.
- Draw a left-to-right Mermaid flowchart with one node per ticket, labeled with its real ID and short title. Show human decisions and external gates as named prerequisite nodes. Draw each direct edge from prerequisite to dependent, including edges from completed tickets. Show independent branches side by side and every incoming edge where branches meet. If the destination cannot render Mermaid, use a table with ticket links and direct blockers.
- Color the static graph by dependency structure. Use green for entry points, neutral for tickets with one prerequisite, and blue for joins that need several prerequisites. Include those meanings in words. Keep completed tickets in their original positions so the paths can still be traced.
- Link each ticket or local file beside the graph. Include the tracker's live child-ticket or dependency view when available. To find the next parallel starts, look for unstarted tickets with every incoming prerequisite verified as cleared. For code prerequisites, check that the change has landed on the branch the dependent ticket starts from.
- Give a brief, dated handoff naming the verified starts, work already underway and the next unlock. If nothing can start, say what must finish first. Treat it as a snapshot. The linked tickets carry subsequent progress. A status-only refresh reads existing tickets and updates the handoff without repeating ticket creation.

Example with fictional tickets. Substitute the published references and snapshot date.

<dependency-map-example>

## What to start, and what waits

Follow arrows from prerequisite to dependent. Green tickets have no prerequisites. Gray needs one. Blue needs every incoming branch.

```mermaid
flowchart LR
  t41["#41 Register attendees<br/>Entry point"]:::entry
  t42["#42 Publish sessions<br/>Entry point"]:::entry
  t43["#43 Print attendee badges<br/>After registration"]:::single
  t44["#44 Sign up for a session<br/>Needs both"]:::join
  t41 --> t43
  t41 --> t44
  t42 --> t44
  classDef entry fill:#d8eedc,stroke:#387348,color:#162c1b
  classDef single fill:#eceef0,stroke:#646b74,color:#21252a
  classDef join fill:#dceafb,stroke:#486f9e,color:#182c46
```

**At filing (2026-11-29)** · [#41](https://example.com/project/tickets/41) and [#42](https://example.com/project/tickets/42) can start in parallel. When #41 lands, [#43](https://example.com/project/tickets/43) can start even if #42 is still underway. [#44](https://example.com/project/tickets/44) needs both.

**Picking this up later?** Check [current ticket progress](https://example.com/project/tickets). Pick any unstarted ticket whose incoming prerequisites have all cleared.

</dependency-map-example>

Implement the whole graph with `/implement-spec`, or pick an unstarted ticket whose prerequisites have cleared with `/implement`, clearing context between tickets.
