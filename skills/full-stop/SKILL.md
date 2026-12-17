---
name: full-stop
description: Implement an issue or spec through a verified PR ready for the user to merge when the user says "full stop", including a closing "Full stop." that reads like emphasis.
compatibility: Requires authenticated GitHub CLI and a route to OpenAI's Sol reviewer, as the full-send skill does.
metadata:
  requires: full-send implementation-proof
  uses: ui-evidence
---

# Full Stop

Do the same work as `full-send`, but stop with the PR ready for the user to merge.
Never merge it.

Read the `full-send` skill as the shared workflow reference. Follow its
implementation step, including assignment of selected GitHub issues to the
authenticated user and `implementation-proof`, then its proof, Sol review,
PR filing, babysitting and description rewrite steps. Apply its conditional
`ui-evidence` capture, publication and final-evidence gate before handoff. The
no-merging rules below take precedence.
An explicit "full stop" request authorizes that
work without a separate "full send" request. That includes full-send's
testing permission. A "full stop" request is the permission for the test
methods Proof needs, even when a project file says to ask first, for
example before computer use. Use those methods directly. Its merge
permission does not apply. The overrides below take precedence.

## No merging

You may commit, push, rebase, fix conflicts, and use `--force-with-lease` on
this task's branch. Never merge, enable auto-merge, enter a merge queue, push
to the default branch, bypass branch protection, or delegate those actions.

Disable existing auto-merge and remove the PR from any merge queue before
work begins; check again before each push. Report these changes. If you
cannot prevent automatic merging, report the blocker before proceeding.

## WIP on pushback

When the PR is open and the user pushes back in any way, such as disagreeing
with the approach, asking for changes, flagging an issue or questioning the
diff, mark the PR WIP before you investigate, edit code or reply:

1. Convert it to a draft (`gh pr ready --undo`, or the PR tool's draft action)
   and prefix the title with `WIP:`, unless it already is and has one.
2. Confirm auto-merge is off and the PR is in no merge queue.
3. If the PR is already merged or closed, stop and report that.
4. If it cannot become a draft, still add the prefix and disable auto-merge,
   and warn the user that the PR remains mergeable.

Report each change between WIP and ready. Keep the draft and prefix while you
discuss or iterate, and when you hand back with the pushback unresolved. Once
it is resolved, remove the prefix and mark the PR ready (`gh pr ready`), then
apply the gate to the current head. When the resolution added commits, push
them first so checks and review bots run on the new head.

## Stop at the gate

Use full-send's merge gate as the readiness check. Replace its merge and
final report steps with a handoff. Proof and review must cover the final diff;
recheck behavior changes and meaningful conflict fixes before handoff.

Fetch the target branch and check the live PR's head, base, checks, reviews,
and mergeability. Confirm it is open and not set to merge without the user.
If someone else merged it, report that instead.

- **Ready to merge:** the merge gate passes, and the PR is neither a draft nor
  titled `WIP:`. Leave the PR open and unmerged.
- **Waiting for required approval:** only human approval remains, and the PR
  is neither a draft nor titled `WIP:`. Confirm that this is the actual
  blocker.
- **Blocked:** explain what prevents readiness, what you tried, and what is
  needed. Keep the draft and `WIP:` prefix while pushback is unresolved.
  Follow full-send's rules for asking the user.

In T3 Code, call `unwatch_pull_request` before the handoff or a question.
Report the PR link, final head, verdict, proof, reviewer outcome, each decision
you made for the user, findings left outside the issue, and remaining risks,
including the issue assignment outcome. State whether the PR is still
open and unmerged, and whether it is a draft marked `WIP:`.
