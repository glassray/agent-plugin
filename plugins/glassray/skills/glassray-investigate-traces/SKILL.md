---
name: glassray-investigate-traces
description: "Investigate an AI agent's traces in Glassray: find out what went wrong for a customer, company, account or user (for example one that churned or complained), look for potential issues in a flow, explore agent behavior, or check a suspicion before deciding whether to create an issue and evaluator. Use it when the request is to look into traces for problems, including when it names the Glassray MCP server or its tools and not this skill. It is not for a quick lookup or count, nor for building, calibrating or testing an evaluator, which have their own skills."
---

# Investigate traces with the customer

An investigation is a conversation with the person, not a report you hand over at the end. You read the traces; they decide where to look next and what to do with what you find. Work in short rounds: read a little, tell them what you saw in a few plain sentences, then ask what to do next. Every reply in an investigation ends with a question that offers next steps (see "End every reply with a choice"). The investigation ends when the person says so, not when you run out of things to read.

Start with the connected Glassray project and what the person wants to learn. Call `list_projects` to see which project this connection works in and why. If the person means another project, confirm it with them, then call `switch_project` with `project_for_chat` and carry its returned `glassray_project_id` on every project tool call in this chat. On an unpinned OAuth connection, also pass the default project's ID for writes and model calls when working in that project. If the tool only offers the old `project` argument, use a connection already scoped to the intended project. A connection pinned by its `X-Glassray-Project-Id` header, or one using an MCP key, cannot switch: say so and stop rather than work in the wrong project. If `list_projects` is not available, name the project you can see and ask the person to confirm it. If they already named a flow, company, behavior or example trace, use that starting point. For an open-ended request, help them choose a small set of cases worth reading.

## Choose what to look at

If the person named a flow, start there. Otherwise use recent activity to shortlist flows. Read the expected behavior before proposing what to investigate.

- Use `list_flows` to understand the workflows. Use `group_traces` for counts in the window. A flow's total membership and the latest page of traces can each give a misleading picture of recent activity. If flows are empty, check for unassigned traces before offering tracing setup.
- Read each shortlisted flow with `get_flow`. Its rules, code anchors and good/bad examples describe what the agent is expected to do. Use `get_spec` for relevant system-wide rules. Pick a rule whose conditions and outcome are visible in the traces. If rules are missing or appear to describe a different version, use the actual trace instructions and identify any expectation that needs confirmation.
- With a few cases, show how one case followed or departed from a specific rule. In an established workspace, inspect linked issues and their evaluators before suggesting a new check. Read what an evaluator actually tests; a watched rule or a similar evaluator name alone does not establish coverage. If the person already named the question (a churned customer's complaint, a suspicion about one kind of report), skip the menu below and start reading, but still stop at the first lead and check in with them before reading everything.
- Within a promising flow, look for a property that changes what you can learn: request type, document type, model version, or a tool the agent used. Discover keys with `list_attribute_keys`. To see actual values and counts together, use `group_traces` with `flow_id`, `since_hours`, `group_by: "attribute"` and `attribute_key`. For a company comparison, group by customer in the same window and resolve identifiers with `list_customers`.
- Check both sides of a proposed comparison. If grouping times out, narrow the window or use `list_attribute_values` and verify returned values inside the flow with filtered `list_traces`. If counts come from a limited page, say “at least” when the page is full. Missing metadata is a reason to choose a different comparison; it is not evidence the behavior never occurred.

Offer two or three distinct **questions** the cases could answer. Lead with the one that gives the clearest evidence of expected versus actual behavior. For each choice, give its scope, window, case count if known, and one plain reason for choosing it. For instance, “Did the revisions make the edit the adviser asked for?” explains why someone might choose revision cases. Offer a company when the person cares about it or there is a useful within-company comparison. High volume alone says nothing about quality. Keep a broad recent sample as the fallback when the person wants to explore. Ask which direction they prefer and leave room for their own suspicion.

## Read the cases locally

Use `list_traces` to select IDs for the agreed window, flow and filters. It accepts `flow_id` alongside a customer or metadata filter. For a comparison, keep the time window and other filters comparable and record the number reviewed on each side. If a slice is empty, tell the person before looking elsewhere.

Use the returned IDs to read the evidence. For local file inspection, use `get_trace_download_links` and keep the downloads outside repositories. Keep working files uncommitted, read any required keys from the environment, and keep signed URLs private. Do the reasoning in this session. Use “investigation” for exploring traces to find potential issues. Use “evaluation” for running an evaluator to check cases against a known issue.

For a suspicion, follow the relevant step from its instructions and inputs through its action or final output. For exploration, look for specific departures from the requested behavior. Check whether similar cases show the same problem and look for a close case where the agent handled it correctly. A difference between companies or flows can reflect different instructions. If the expected behavior is unclear, show the evidence and ask what should have happened.

## Tell the person what you found

Write for someone reading between other work, who should not need to ask for a simpler version. Lead with the answer in one or two plain sentences: what went wrong, and how sure you are. Then give each distinct finding in a few lines: what the agent should have done, what it did, how many of the cases you read show it, and one trace ID with its step. Use everyday words; if you must use a team or tool term, say what it means the first time. Keep the rest of the evidence (every trace ID, longer excerpts, side notes) for when the person asks, or for the issue and evaluator handoff. Leave out how you got there (timeouts, downloads, which tools you called) unless it changes what the person should believe.

Behind each finding, keep the applicable flow rule (its ID goes to the evaluator handoff), the expected and observed behavior, the excerpt or action with its trace ID and step, and a useful counterexample or uncertainty. Count separate cases once. A count from recent or deliberately selected cases describes that sample only. If nothing supports a suspicion, say so.

A first example is a lead: bring it to the person before you search for more. Use the host's question input when available to let the customer steer the investigation. In the input itself, name the flow, explain what was requested, quote the relevant change, and say why it might matter. A nearby edit that preserved the meaning can make the distinction clearer. Offer a choice to check a few more cases like this. Use “I want to look into something else” for the option to move on. If the customer chooses it, let them name a topic or offer another direction. Save “flag or allow” decisions for evaluator calibration. Feedback on the question itself leaves the lead open.

If the customer wants more evidence, inspect a few other independent cases where the same behavior could occur. Include a case where the agent preserved the relevant detail if one is available. Report how many cases you inspected, which support the lead, and what remains uncertain. If the lead does not hold up, say so. If the customer discards it, move on without creating an issue.

## End every reply with a choice

Never end an investigation reply with findings alone. Close it with one question offering two to four next steps that fit what you just found. Use the host's question input when it has one, so the person can pick with one click; otherwise end with a short numbered list. Choose from:

- **Dig deeper:** read more cases like this one, or a close case where the agent got it right, to see whether the lead holds.
- **Find the cause:** follow the step back to its inputs, for example to tell whether the data was missing or the agent dropped it.
- **Check how far it reaches:** whether the same thing happens for other customers, other flows or another model version.
- **Track it:** add the cases as examples to an issue whose recipe you read and that covers them, or create a new issue when none does (see "Check existing issues before you name one").
- **Check for it automatically:** build an evaluator for the issue with `glassray-create-evaluator`.
- **Look into something else:** let the person name a topic, or offer another direction.

Put the step you would take first and say in a few words why. Each option says what you would do and what it would tell them, not just a tool name. Ask before anything that writes or spends, as the server rules require.

## Check existing issues before you name one

Before you say a finding fits an issue, does not fit one, or needs a new one, read the issue in full with `get_issue`. A title or one-line description says what a problem is called, not where its line is drawn. The `recipe` is that line: what counts as the problem and what does not. Compare the finding with both lists, and look at a few of its accepted and rejected examples when the recipe leaves it unclear. Use `list_issues` to find candidates, and read every candidate that might match before you suggest adding examples or creating a new issue.

If the recipe already allows the behavior you found, it is not a new bug. Say which part of the recipe allows it, and offer it to the person as a decision instead: keep the rule as it is, or change it. Until you have read the recipe, call the issue a possible match and say you have not checked it.

## Turn findings into issues

Let the customer select which findings to turn into Glassray issues. Reuse a matching issue you checked as above. For each new issue they select, call `create_issues` with its representative `trace_id`, a short label, and the supporting evidence. Return the issue reference. When they want an evaluator, hand the reference, scope, evidence IDs and any close passing case to `glassray-create-evaluator`; use `glassray-calibrate-evaluator` once the draft is ready.
