---
name: implement-spec
description: "Implement the result of /to-spec and /to-tickets in code: the whole spec on one integration branch, each ticket proved by its own fresh implementer."
metadata:
  requires: implementation-proof code-review
  uses: uat flow-walk github/gh-stack@gh-stack mattpocock/skills@setup-matt-pocock-skills
disable-model-invocation: true
---

You have been provided a spec. This spec should have tickets associated with it, describing how to implement the spec.

The issue tracker should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

The goal is the entire spec implemented on a single **integration branch**, each ticket built and proved through the `implementation-proof` method, and the result ready for the user to file as one pull request or a short stack of them.

The tickets form a **task graph**. The **frontier** consists of unstarted tickets whose blocking changes have landed on the integration branch and whose other prerequisites are verified as cleared.

Start every subagent with a fresh context window.

Communication to and from subagents should be sparse. Communicate primarily through **context pointers**: to the spec, tickets, notes, and previous commits. Don't duplicate information already available via pointers.

**Implementer subagents** should be run in the background where possible for maximum concurrency.

## Steps

1. **Read the graph.** Read the spec and every ticket in full, including comments, to understand the task graph. Note the default branch's current commit and read the project's review and merge rules, which set step 7's review rounds. Create one notes directory outside the repo that every subagent can read; pass its path to each.

2. **Plan in one stop.** For each ticket, start a **planning subagent** that calls the Skill tool with "implementation-proof" and states that method's first step for the ticket without editing code, exploring the codebase and any external documentation the ticket needs. You are its caller: it records what is open in the notes directory instead of asking the user, and its Shape is one branch. It saves its entries and notes there too, with what its ticket provides to other tickets and assumes from them, so the plans can be reconciled before you ask.

   Then choose the delivery shape by that method's Shape entry, applied to the spec as a whole: each layer is a group of tickets, and a layer holds only tickets whose blockers sit in it or below it. When the `gh-stack` skill is not installed, keep one pull request and say so.

   Find the acceptance criteria that span tickets, such as a user flow that crosses them, and choose step 7's runtime check for them from `implementation-proof`'s table now, with anything it will need from the user.

   Settle from the spec and tickets whatever they already decide. Ask the user everything still open across all tickets in one stop, together with a stack the user or the project did not ask for, each layer's tickets named in a line. With nothing open, go straight on. Save the answers beside the entries.

3. **Create the integration branch** from the default branch.

4. **Implement the frontier.** Before dispatch, verify each ticket's other prerequisites using the sources recorded on it. Exclude tickets with outstanding or unverified prerequisites. If unfinished tickets remain and all are waiting on prerequisites, report the blockers and pause before proceeding to delivery. Use a fresh **implementer subagent** for each frontier ticket, each in its own worktree on its own branch. Each implementer subagent:
   - confirms its worktree is based on the integration branch tip before starting, and resets onto it if not;
   - notes that tip, then calls the Skill tool with "implementation-proof" and follows it for its ticket, comparing against that tip, starting from the entries and answers step 2 saved. You are its caller, and its Shape is one branch;
   - reports anything newly open as a blocker instead of waiting for it. Answer it from the spec, the tickets or step 2's answers, asking the user once for whatever blockers are pending together, then resume each with its answer while the others keep going;
   - hands its runtime check or its review back to you when it cannot start subagents of its own: run that skill for the ticket against its worktree, and resume it with the findings;
   - runs the app on its own port and data when another implementer may be running it at the same time;
   - merges the integration branch tip into its own branch and runs the method's required checks before reporting done, with the method's report.

   For a batch that is green only at its run's final integrate-and-verify ticket, name the batch's own tests as the stand-in for the required checks, for the method and for that last run; the final ticket keeps the required checks.

5. **Merge each finished ticket** with a **merger subagent**, one at a time, as one commit per ticket that names it. First check the report covers every step of the method, and send a gap back to its implementer. The integration branch advances only once the required checks pass on that commit. The implementer's run stands when it ran on the same tree as that commit, against the same base, except for checks that read commits or their messages, which run on the merge commit; otherwise run them again. A failure in the merge commit itself, such as its message, the merger fixes and checks again; a failure in the ticket's code goes back to that ticket's implementer, and its fix lands on the ticket's branch before the merge is tried again. When the tickets make a run of batches green only at a final integrate-and-verify ticket, as a wide refactor may, those batches advance on their own tests and the required checks gate that final ticket. If a merge changes the **frontier**, kick off implementer subagents for the newly ready tickets.

6. **Cut the layers.** For a stack, the integration branch is the top layer. Give each layer below it a branch at the merge commit of its last ticket, bottom up, and make the branches a stack with the `gh-stack` skill, stopping short of its submit step. The ticket commits already separate the layers' concerns, so this adopts finished branches rather than splitting mixed work. When the grouping needs tickets in a different order, reorder only tickets that do not depend on each other, and run the required checks again at every cut. No cut falls inside a run of batches that is green only at its final ticket. Redraw layers as the method allows when the work showed a better split. When the stack cannot be made, keep one pull request and say so.

7. **Check the whole.** Run the runtime check step 2 chose for the criteria that span tickets once, on a build of the top of the integration branch, calling `uat` or `flow-walk` yourself as the one who built the change, as `implementation-proof` does, not through a delegate. Then call the Skill tool with "code-review": for one pull request on the integration branch against step 1's commit, passing the spec; for a stack on each layer against its parent's tip, passing that layer's tickets as what it must satisfy and the spec and layer map as context. Criteria that span layers are judged at the top layer.

   Fix every substantive finding from either in a fresh implementer subagent that starts from the saved entries of the tickets the fixes touch, states or amends the entries the fixes need, follows the method's steps 2 and 3 for them, runs its comment audit and the required checks, and leaves review to the next round. A fix goes on the layer that owns the code it changes; rebase the layers above it with the `gh-stack` skill and run the required checks at each layer. When a fix changes what this step's runtime check covered, run that check again on the top layer's build.

   Review again each layer whose own diff the fixes changed, and each layer above whose behavior they change, or the integration branch for one pull request, passing every substantive finding from earlier rounds, and recheck at the top layer each finding judged there whose fix landed on a lower layer. Count rounds per layer from this step's first review, as the method's step 4 counts them, and stop when a round finds nothing substantive or the reviews run out.

8. **Close and report.** When the issue tracker closes work through pull requests, leave the tickets open for the pull request to close and list them. Otherwise resolve each ticket the way the issue tracker closes work. A ticket whose acceptance criteria an open finding shows unmet stays open, and the report says why. Clean up all implementer subagent worktrees.

   Report the integration branch, or each layer's branch with its tickets; each ticket's **Proves** lines with the evidence observed or "unproven" with the reason; every runtime check's result, including step 7's; the required checks' results, with each one the host could not run and why; the review rounds each layer used, with its open findings and unreviewed fixes; each decision made for the user; and findings left outside the spec. Pushing and pull requests wait for the user to ask.
