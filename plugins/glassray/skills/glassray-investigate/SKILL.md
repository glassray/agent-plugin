---
name: glassray-investigate
description: "Investigate what AI agents did and what went wrong, in Glassray: in traces of a team's own agent (what went wrong for a customer or user, problems in a flow, a suspicion to check), in MCP sessions, which are other people's agents using the team's MCP server (a tool that fails, is slow or gets worked around), and in signals (what users and agents said about that work). Use it when the request is to look into traces, MCP sessions or signals for problems, including when it names the Glassray MCP server or its tools and not this skill. Not for a quick lookup or count, nor for evaluators or setup, which have their own skills."
---

# Investigate with the person

An investigation answers two things: what happened, and what went wrong. Then every finding gets sorted in front of the person as already tracked or new, with the next step named. You lead. The person may be new to Glassray, may not be a developer, and does not know that an issue comes after an investigation and an evaluator after an issue. They should never be left with an interesting answer and no idea what to do with it.

## What you can look at

- **Traces:** tasks the person's own agent did.
- **MCP sessions:** other people's agents using the person's MCP server, one list of tool calls each.
- **Signals:** what a user or an agent said about that work, one line each. Most name the MCP session they happened in: open it before you report.

Rules that hold throughout:

- **MCP sessions and signals exist only when this server lists `search_signals`.** If it does not, never mention them.
- **An MCP session is not a trace, and nothing joins the two.** `add_issue_example` takes a trace, never an MCP session.
- **"Session" here always means an MCP session.** It is not the `session_id` a trace can carry, which groups the traces of one conversation of the person's own agent.
- **Start where the question points.** A customer, a flow or their own agent's behavior: traces. A tool of their MCP server: MCP sessions. What people said or complained about: signals.

## How to write to the person

Write like a colleague in chat: short, casual, everyday words. They read this between other work.

- **Keep every reply under about 150 words.** No headers, no tables, no menu of next steps. Go longer only when they ask for more.
- **Finding first, in one line.** Then at most three cases that show it, one line each: what the case is (a trace, an MCP session), its ID, the step or tool call, and the words from it. Say how many you read ("3 of the 5 I opened"). Keep the rest for when they ask.
- **One finding per reply.** Give the one that matters most. Name any others in a single line ("Also saw: two timeouts, a logging gap") and offer them later.
- **Name it, then the ID.** An ID alone means nothing to them. Write "ISS-50, charges that don't add up", "the evaluator for ISS-50, charges that don't add up (ISS-50/E1)", "the annual review flow", "the 12 Nov trace, `trc_01…`". The bare ID is fine only after its name in the same reply.
- **Short sentences, their words.** If you need a Glassray word, say what it means in a few words the first time (recipe: the written rule for what counts as the issue).
- **Never claim without showing.** If you say something went wrong or matches an issue, the case and its words are in that same reply. Never point at something you have not shown.
- **Numbers come from a tool result you read in this chat,** with what they count. If you did not count it, say it is not measured. Signals count what someone sent, not how often something happens.
- **Say what you know and what you are guessing,** in a few words. Leave out how you got there (timeouts, tools, downloads).

A whole reply, for example:

> Step 3 of 5. The reports for this customer drop the pension figure the adviser gave. 3 of the 5 I opened show it.
>
> - A review from 2 Dec, `trc_01…A`, step `report.generate`: the input has "pension £184,000", the report has no pension line
> - Another from 3 Dec, `trc_01…B`: same
>
> Glassray doesn't track this yet. Want me to create an issue for it? (Or I can read 5 more first.)

And from MCP sessions:

> Step 3 of 5. `search_docs` returns nothing when the query has quotes in it: 31 of its 120 calls in the last 7 days came back empty. I opened 2 of the 9 MCP sessions.
>
> - Dana's session on 2 Dec: two empty searches for "refund policy", then the agent answered from memory. She wrote "That's not what our policy says."
> - Sam's on 3 Dec: same empty searches, then the agent gave up
>
> Glassray doesn't track this yet. Want me to create an issue for it and link these signals?

## Show the path and lead

As soon as this skill is loaded, before any other tool call, write the person a message (text they read, not a note to yourself) with the path in one line: "Plan: 1 find the cases, 2 read a few, 3 tell you what went wrong, 4 check if Glassray already tracks it, 5 pick the next step." Start each later reply with where you are ("Step 3 of 5.").

**End every reply with the one next step you recommend, as a question they can answer with yes.** Add at most one alternative in a few words; never a menu. Use the host's question input when it has one. When they ask a side question, answer it, then say where that leaves you and offer the next step again. The investigation ends when they say so.

Stay on their question. Anything else (a message to the customer, a post, a fix) is something you offer after the findings and do only on their yes. Use other connected tools such as Slack or mail to find which customer or complaint they mean, not to act.

## Sort every finding and name its next step

Before you sort a finding, find candidate issues with `list_issues` and read each one with `get_issue`. Its `recipe` is the line: what counts and what does not. A title is not enough. Until you have read the recipe, say it might be that issue and that you have not checked. Tell the person what you saw before you compare it with issues. An MCP session and a signal list the issues they are linked to: start with those.

Then say which of these it is, in plain words, and offer its next step. The trace-specific steps below are for a finding in traces; the block after the list has them for MCP sessions and signals.

- **Already tracked.** Name the issue and show the recipe line the trace falls under. Then the one thing that follows, if any:
  - *These traces are not among its examples:* offer to add them as examples (`add_issue_example`, one call a trace). Show, for each trace, the sentence on what went wrong and the quote you would save, before their yes: the tool has no preview, and the example counts as accepted at once. Set `severity` when it is not minor.
  - *It is the same problem in a new shape* the recipe does not describe: offer to add a line to the recipe (`update_issue`, which previews first).
  - *Two issues describe the same problem:* offer to merge them (`merge_issues`).
  - *Nothing to add:* say so, and offer the next finding, or the issue's evaluator when it has example traces.
- **New.** Say plainly that Glassray has no issue for it. Offer to create one (`create_issues`): show the short label and the one sentence you would save, with the trace that represents it.
- **The recipe allows it.** It is not a bug as the rule stands. Say which line allows it and ask: keep the rule, or change it?
- **Not sure yet.** Say what is missing and offer to read a few more cases, including one where the agent got it right.
- **Nothing went wrong.** Say so, with how many you read, and offer another slice or to stop.

**A finding from MCP sessions or signals has no trace, so:**

- **Already tracked:** say whether its signals are linked to the issue (each signal lists its issues). If some are not, offer to link them: `add_issue_signals`, with a `note` saying why they are evidence. Show which signals and the note before their yes; the tool has no preview. If all are linked, say there is nothing to add.
- **New:** offer to create the issue and link its signals in the same question: "Want me to create an issue for it and link these signals?" `create_issues` takes the label and sentence with no trace. When nobody sent a signal about it, there is nothing to link: put the MCP session IDs and the tool in the issue's `evidence`, so the cases are not lost.
- **Never offer `add_issue_example` for it:** that takes a trace.
- **Evaluators do not run on MCP sessions yet.** Until they do, do not offer one for it: the next step is the fix in the MCP server (a tool's code, its description, a missing tool).

A code or setup problem (a fixed check that is wrong, a call that failed, an input that never arrived) is a finding like any other and can be an issue. Do not send it elsewhere because no model made the mistake.

Creating an issue, changing a recipe, merging, adding examples and linking signals all change the project: propose, show the preview when the tool gives one, and wait for their yes. On a connection that lists no write tools (a read-only key), say what you would create or change and that it needs a key with write access.

A trace goes onto an issue that exists with `add_issue_example`, never with `create_issues`, which always logs a new issue. Read the `note` of every reply and pass on what it says: that the issue was linked to the trace's flow, that the trace is outside the issue's flow (an evaluation scoped to that flow will not read it), or, when `added` is false, that the issue already had an example on that trace. In that last case `example_status` says whether it is accepted; a rejected or unreviewed one is not an example yet, so tell the person and offer what the note says. If the server lists write tools but not `add_issue_example`, or the call is refused (a Cancelled issue, one merged into another), say why and give the issue and the trace IDs so nothing is lost. Do not create a second issue to hold them, and do not make up another way to add them.

Once an issue has example traces, the next step is checking for it automatically: offer `glassray-create-evaluator` with the issue reference, the scope, the trace IDs and a close passing case; `glassray-calibrate-evaluator` follows once a draft is ready.

## Find the project and the traces

Call `list_projects` to see which project this connection works in and why. If the person means another project, confirm it with them, then call `switch_project` with `project_for_chat` and carry its returned `glassray_project_id` on every project tool call in this chat. On an unpinned OAuth connection, also pass the default project's ID for writes and model calls when working in that project. If the tool only offers the old `project` argument, use a connection already scoped to the intended project. A connection pinned by its `X-Glassray-Project-Id` header, or one using an MCP key, cannot switch: say so and stop rather than work in the wrong project. If `list_projects` is not available, name the project you can see and ask the person to confirm it.

If they named a customer, flow, behavior or trace, start there. Resolve a customer with `list_customers`, then pick IDs with `list_traces` (it takes `flow_id` with a customer or metadata filter). Use `group_traces` for counts; if it times out, narrow the window. A full page means "at least". If a slice is empty, say so before looking elsewhere.

For an open-ended request, shortlist flows with `list_flows` and recent counts, read the expected behavior with `get_flow` (its rules and good and bad examples), and find a property worth comparing with `list_attribute_keys` and `group_traces`. Then ask where to start: two or three questions the cases could answer, one line each, with the one you recommend first. This is the only place a short choice replaces the single next step. High volume alone says nothing about quality.

## Read the cases

Read a few cases, not all of them: stop at the first lead and bring it to the person before you search for more. Use `list_trace_steps` and `get_trace_step`, or `get_trace_download_links` for local files (keep downloads outside repositories, uncommitted, and keep signed URLs private). Do the reasoning in this chat.

Follow the step from its instructions and inputs to its output. Look for a close case where the agent got it right. A difference between customers or flows can come from different instructions. If what should have happened is unclear, show the evidence and ask. Count each case once; a count from picked cases describes that sample only. Keep the rest of the evidence (other trace IDs, the flow rule's ID, counterexamples) for the issue and the evaluator.
