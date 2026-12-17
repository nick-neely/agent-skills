---
name: leaving-pr-comments
description: Use when drafting or posting GitHub issue or PR comments, including review comments on someone else's PR drafted for the user to post, inline reviews, replies in the user's voice, and explanations before resolving feedback.
---

# Leaving PR Comments

1. **Confirm intent and target.** Return drafts and review findings in chat. A request for a draft takes precedence over a workflow's default. Post only when the user's request or active workflow authorizes posting that response. Verify the issue or PR, thread, diff side and current line as applicable.
2. **Write the response.** Lead with the conclusion. Cite the code, behavior, check, reproduction or fix commit that supports it. Distinguish observed facts from judgment and deferral from implementation. Keep the response concise and useful to the reviewer.
   - **Default.** Write in first person in the user's voice, with no agent byline or added signature. Attribute personal experiences, opinions, or commitments to the user only when they supplied or approved them.
   - **Attributed comments.** Use an agent byline when the user requests one or when the workflow or project rules specify one, such as for an automated PR review. Use the specified format and the human-readable model name that the harness, runtime information or model catalog reports. Treat a reported model name as public, and keep it even when it is newer than your training data or unfamiliar. Use the harness or workflow name alone only when no model name is exposed; never guess or substitute another model's name. If the user explicitly asks to omit required attribution, keep the comment as a draft and ask how to proceed.
   - **Runtime verification.** Run untrusted PR code only in an isolated environment without credentials or access to the reviewer's files. This includes setup, tests, and reproductions. If isolation is unavailable, use static evidence and say which behavior remains unverified.
3. **Preview.** Check the full Markdown, quotes and attachments for secrets or private context. Preserve literal content with a structured tool argument or body file. Verify quoting and blank lines.
4. **Post and verify.** Submit once. Read back the saved comment or review and retain its URL. If a request times out, check whether it succeeded before retrying. Resolve a review thread only after the explanation was saved successfully and its finding is accounted for. Leave unresolved disputes or blocking findings open.

## Review comments on someone else's PR

Use these steps to turn review findings into a first round of comments on another author's PR. Apply **Confirm intent and target** before choosing where to deliver the comments.

1. **Select.** Read the PR description, its checklist and every existing thread, including bot reviews. Account for every open blocker. Link its existing thread or draft a comment when there is no thread. Draft a reply in the existing thread when the user asks for one or when you have new evidence. Skip duplicate comments and settled findings. Keep up to five optional comments by default, ranking concrete consequences ahead of nits. Prefix quick fixes and code smells with "Nit:" and substantive nonblocking concerns with "Not blocking:". When the code differs from the ticket, verify whether the team agreed to the change. Ask to update the ticket for a confirmed decision. Flag an unexplained mismatch as a finding. List skipped findings and the reason for each.
2. **Verify** every kept finding on the current PR revision. Confirm the anchor in the diff, reproduce or trace the behavior, and check the suggested fix. Keep findings the PR introduces, worsens, or leaves unresolved within an in-scope requirement. Run tests only when a claim depends on runtime behavior. Phrase whatever remains inferred as a question.
3. **Match the voice.** Read about ten of the user's recent review comments in this repository and match their register: length, casing, softeners, and how they cite code and lines. Without that history, write plainly: file names and identifiers as plain text, "line 40", and backticks only for code expressions.
4. **Draft** each comment in one to three sentences for an engineer: the consequence, then the proposed fix as a question ("Could this take just the id?"). Ask an open question only for a product or scope decision with no clear fix. Keep the non-obvious evidence - a line in another file, a precedent to copy, an API that already exists - and leave call-site mechanics and obvious benefits to the author. Name the file and symbol when the referenced code is off the anchored line. Default to "we"; use "you" for an action that is clearly the author's. Add at most one positive comment, when a specific test or design earns it.
5. **Deliver.** For drafts, return each comment in chat with its anchor (file, verified diff side, line range, head SHA), paste-ready text in a fenced code block, and one line outside the block with the severity and evidence. Add a two- or three-sentence review body naming what reads well and which comments matter most. Recommend Comment by default or Request changes when a finding should block. For authorized posting, use **Preview** and **Post and verify**.

## Replies and follow-up checks

For a reply, read the existing thread and check the current head. Answer the author's question or state the new evidence in one or two sentences, including the smallest fix when one is still needed. Say "Fine as a follow-up" only when that matches the user's stated position. Apply **Confirm intent and target** to decide whether to return the reply in chat or use **Preview** and **Post and verify**.

After new commits, report each earlier finding as fixed or still open with the evidence, then say whether the PR is approvable.
