---
name: good-agent-tracing
description: "Add, audit or fix the spans an AI agent records, so a person or an LLM judge can follow what the agent did, see where it went wrong, and tell which version did it. Covers trace structure (one task per trace, nested steps, linking ids, metadata), what to record (model calls, instructions, tool calls, RAG chunks, empty results and failures, structured answers), versioning, human feedback, size limits, and redaction. Use when asked to add tracing or observability to an agent or LLM app, to review or improve existing traces, to make traces usable for evals or LLM judges, or when traces are too noisy, empty or useless."
license: MIT
metadata:
  author: glassray
  version: "0.2.0"
  homepage: "https://github.com/glassray/good-agent-tracing"
---

# Good agent tracing

A trace is useful when whoever reads it, a person or an LLM judge, can follow what the agent
did, see where it went wrong, and tell which version of the agent did it. Most agent traces
fail that test: they record that the agent ran, not what it saw or why it answered the way it
did.

This skill decides **what goes in the spans**. It works with any backend that accepts
OpenTelemetry. Where the traces go is a separate job: to send them to Glassray (endpoint,
key, Glassray's own tags, a verified test trace), use the `glassray-setup-tracing` skill.

Three modes. Pick the one the person asked for:

- **Add**: instrument an agent that has no tracing, or only the default per-call tracing.
- **Audit**: check existing tracing against the checklist and report what's missing, without
  changing code.
- **Fix**: apply the audit's findings, one item at a time.

When the request is vague ("make our traces better"), run Audit first and show the findings
before changing anything.

## 1 · The checklist

Each item is something a trace needs, with the reason in one or two lines.

**Structure**

1. **One task per trace.** One trace = one job the agent was given: one question, one report,
   one ticket, one code change. In a chat, one trace per user message. Never one trace for a
   whole batch: a nightly job over 200 tickets in one trace hides the one a customer
   complained about. Start a trace per item and record the batch as `app.batch_id`.
2. **Every step under one root span.** Model calls, tool calls and retrieval for that task are
   children of one root span, not one loose trace per model call. The real mistake is usually
   a few steps before the wrong answer, so the steps have to be seen together. When work moves
   to a background job or another service, propagate the W3C `traceparent` so it joins the
   same trace.
3. **Ids that connect traces.** The broadest id (conversation, workflow run) in `session.id`.
   The system's own ids as attributes (`app.report_id`, `app.ticket_id`), always real ids,
   never values built from the data. Same task: continue the trace. A new task started by
   another: a new trace with a span link to the one that started it.
4. **Metadata to filter by.** Most questions are about groups of traces (one customer, one
   deploy), and a field that wasn't recorded can't be added to old traces.

   | What it records        | Attribute                                   | Where                   |
   | ---------------------- | ------------------------------------------- | ----------------------- |
   | Which agent            | `service.name`                              | resource                |
   | Which code version     | `service.version` (the commit)              | resource                |
   | Where it ran           | `deployment.environment.name`               | resource                |
   | The conversation       | `session.id`                                | root span               |
   | The customer / account | the attribute your backend reads (below)    | root span               |
   | The user               | `user.id`                                   | root span               |
   | The system's own ids   | `app.report_id`, `app.ticket_id`, …         | root span               |
   | Which prompt version   | `app.prompt_hash`                           | root span or model span |

   For the customer, Glassray reads `glassray.customer` (and picks the project from the
   ingest key, not from the environment attribute); other backends have their own key. Then add
   product fields: ask "which groups would I compare if the error rate went up?" and record
   one field for each.
5. **Request and answer on the root, detail on each step.** `input.value` on the root is what
   came in, `output.value` is the final result. An empty root makes the whole trace look empty
   in most trace lists. Large content goes on the step that produced it, once. Token counts go
   only on model-call spans: backends sum them across a trace, so a total on a parent counts
   twice.

**What to record**

6. **Each model call** as its own span: the full prompt as sent (after templates are filled,
   search results added and context cut), the full response, the model and the token counts.
   Use the OpenTelemetry GenAI attributes so backends mark the span as a model call and price
   it: `gen_ai.operation.name = chat`, `gen_ai.provider.name`, `gen_ai.request.model`,
   `gen_ai.response.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`,
   `gen_ai.usage.cache_read_input_tokens` where the provider reports caching, and the prompt
   and response as JSON in `gen_ai.input.messages` / `gen_ai.output.messages`. The prompt in
   code isn't the prompt the model gets.
7. **The instructions as text**: the system prompt and any rules or policy on the span that
   used them, not a label like `prompt v6`. Add `app.prompt_hash` (first 12 characters of a
   SHA-256) so traces can be grouped by exact instructions.
8. **Every tool call's input and output**: web search, database query, page read, MCP tool,
   API call, each its own span with `input.value` and `output.value`, marked as a tool with
   `gen_ai.operation.name = execute_tool` and `gen_ai.tool.name`. The output is what most
   traces skip and what decides the diagnosis: a search that never found the rule and an agent
   that ignored it look the same without it.
9. **For RAG**: the query the retriever actually ran (with rewrites), every chunk returned in
   full with source, id and score, which chunks were kept after reranking, and the final
   prompt. That tells "never found" from "found but dropped" from "given but ignored". Too
   many chunks for one span: split across child spans, never drop chunks.
10. **Empty results and failures explicitly.** "Found nothing" sets `output.value` to an empty
    list, so it differs from "not recorded". Failures (tool error, timeout, budget run out)
    set the span status to error with the reason, including failures inside an HTTP 200 whose
    body says it failed.
11. **The final answer as structured fields** on the root: the decision, the reply the user
    sees, and each claim with a pointer to the tool output behind it. A judge can then check
    one claim against one piece of evidence. Copy the decision to a root attribute
    (`app.decision`): backends filter on attributes, not on fields inside a JSON output.

    ```json
    {
      "decision": "visa_required",
      "reply": "Yes. You'll need a tourist visa before you travel.",
      "claims": [
        {
          "claim": "UK passport holders need a tourist visa for Japan",
          "evidence": "web_search result 1"
        }
      ]
    }
    ```

**Comparing versions**

12. **Which version ran**: the commit as `service.version` (from CI:
    `OTEL_RESOURCE_ATTRIBUTES=service.version=$(git rev-parse HEAD)`), `app.git_dirty` for
    local runs with uncommitted edits, and `app.prompt_hash` per prompt or rules file that
    changes without a deploy.
13. **Human feedback**: thumbs, edits (text before and after), reviewer decisions and customer
    replies as a short span carrying the same ids as the answer's trace, linked to the
    answer's root span when its trace and span id were stored with the answer. This is the
    ground truth a judge is checked against.

**Safe and affordable**

14. **Cut repetition, not evidence.** Most size is the same content again and again (the same
    system prompt on every call, the same document in several steps). Record it once with a
    hash, but only if the backend can show the full content from the reference. Cap only the
    rare enormous field and set `<attribute>.truncated = true` on it. Keep export batches small
    (32 spans, not the default 512) once spans carry full documents.
15. **Tracing never breaks the agent.** Tracing code (serialising, hashing) is wrapped so
    errors are logged and dropped. `BatchSpanProcessor` with an export timeout, never
    `SimpleSpanProcessor` in production.
16. **Secrets and personal data removed before export**: keys, tokens and credentials, and
    personal data not needed to grade the answer (emails, phone and account numbers), from
    content and from error messages alike (a stack trace or an exception's text can carry a
    token or a request body), in one place (a helper every content write goes through, or a
    span processor) with placeholders such as `[email]` and `[secret]`. A field that can't be cleaned safely gets a description
    and a hash instead of the content.

## 2 · How to work

### Add

1. **Find the task boundary**: where one task starts and ends (the request handler, the job
   loop, the chat-turn handler). The root span goes there; in a batch loop, inside the loop.
2. **Check what's already there**: an OpenTelemetry setup, an LLM SDK's auto-instrumentation
   (OpenAI, Anthropic, LangChain, LlamaIndex, Vercel AI SDK), a vendor SDK. Reuse it; never
   add a second tracer provider.
3. **Set up the provider once** with the resource attributes of item 4 and a
   `BatchSpanProcessor` (§3). If no backend is chosen yet, use a console or local exporter and
   ask before sending data anywhere new.
4. **Open the root span per task**: set its input, ids and metadata, run the work inside its
   context, set its output at the end.
5. **Wrap each tool call and retrieval step** in a child span with input and output (items 8
   to 10). Model calls usually come from auto-instrumentation: check they nest under the root
   and carry the prompt, response, model and tokens (some need content capture switched on,
   for example `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`). Add a manual span
   if not.
6. **Structure the final answer** (item 11) when the agent returns free text that contains a
   decision. Only if that needs no change to the prompt; otherwise report it and leave it.
7. **Add versioning** (item 12) and a **feedback hook** (item 13) where the product already
   collects feedback.
8. **Add the safety layer**: redaction (16), size caps (14), safe wrappers (15).
9. **Verify** with one local run: one trace per task, everything nested, root input and output
   set, tool outputs present. Show the person one trace's span tree. When the backend is
   Glassray, `get_trace` over its MCP server shows the same tree.

### Audit

Read the tracing code and, if the person can share one, a real exported trace. Report every
item in checklist order:

```markdown
## Tracing audit: <agent name>

Read: <files read>, <trace inspected, if any>

| #   | Item                         | Status  | Evidence                                    | What's wrong                    |
| --- | ---------------------------- | ------- | ------------------------------------------- | ------------------------------- |
| 1   | One task per trace           | ok      | `worker/run.py:42` starts a span per ticket |                                 |
| 2   | Steps under one root span    | missing | `openai` auto-instrumentation only          | Each model call is its own trace |
| 8   | Tool call inputs and outputs | partial | `tools/search.py:18` records the query      | Results not recorded            |

### Fix first

1. **Item 2**: open a root span per ticket in `worker/run.py` so model calls nest under it.
2. **Item 8**: record search results as `output.value` in `tools/search.py`.
```

- **Status** is `ok`, `partial` or `missing`; `n/a` only when the item can't apply (item 9
  without retrieval).
- **Evidence** is a file and line, or a span name from a real trace. Never `ok` without it.
- **What's wrong** is one plain sentence about the effect ("you can't tell a missed rule from an
  ignored one"), not the implementation.
- **Fix first** is ordered by how much each fix helps a reader grade an answer: items 2, 5, 8
  and 9 usually first, 12 to 16 after.

### Fix

Work through the audit's findings in order of impact, one item per change so each can be
reviewed on its own. After each change, run the verification from Add step 9.

## 3 · The core code

Python, with the OpenTelemetry SDK
(`pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-http`). If a provider
already exists, keep it and add only the helpers.

```python
import hashlib, json, logging, os, re
from contextlib import contextmanager
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import Status, StatusCode

# service.version comes from OTEL_RESOURCE_ATTRIBUTES (item 12): an explicit value here would win over it.
provider = TracerProvider(resource=Resource.create({"service.name": "travel-assistant"}))
provider.add_span_processor(BatchSpanProcessor(
    OTLPSpanExporter(timeout=30),        # endpoint and headers from OTEL_EXPORTER_OTLP_* env vars
    max_export_batch_size=32,
    export_timeout_millis=30_000,
))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("travel-assistant")
log = logging.getLogger("tracing")

MAX_CHARS = 1_000_000
_PATTERNS = [
    (re.compile(r"\b(sk|pk|rk)-[A-Za-z0-9_-]{16,}\b"), "[secret]"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}"), "Bearer [secret]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email]"),
]

def redact(text):
    """Secrets and emails out of any text bound for a span: content, error messages."""
    for pattern, placeholder in _PATTERNS:
        text = pattern.sub(placeholder, text)
    return text

def set_content(span, key, value):
    """Every content write goes through here: redacted, capped, flagged when cut. Never raises."""
    try:
        text = redact(value if isinstance(value, str) else json.dumps(value, default=str))
        if len(text) > MAX_CHARS:                   # only when cut: a root scalar is also a filter
            span.set_attribute(f"{key}.truncated", True)
        span.set_attribute(key, text[:MAX_CHARS])
    except Exception:
        log.warning("tracing: could not record %s", key, exc_info=True)

@contextmanager
def task_span(name, *, session_id, request, **ids):
    """One trace per task. Model and tool spans opened inside nest under it."""
    with tracer.start_as_current_span(
        name, record_exception=False, set_status_on_exception=False,
    ) as span:
        span.set_attribute("session.id", session_id)
        for k, v in ids.items():
            span.set_attribute(f"app.{k}", v)
        set_content(span, "input.value", request)
        try:
            yield span
        except Exception as e:
            span.set_status(Status(StatusCode.ERROR, redact(str(e))[:300]))
            raise

def traced_tool(name, fn, **kwargs):
    """A tool call with its input, its full output, and explicit empty or failed results."""
    # The except below records the error once, redacted: the span's own handling would add
    # the raw exception text, so both of its defaults are off.
    with tracer.start_as_current_span(
        name, record_exception=False, set_status_on_exception=False,
        attributes={"gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": name},
    ) as span:
        set_content(span, "input.value", kwargs)
        try:
            result = fn(**kwargs)
        except Exception as e:
            message = redact(str(e))[:300]            # error text can carry secrets too
            span.set_status(Status(StatusCode.ERROR, message))
            span.add_event("exception", {"exception.type": type(e).__name__, "exception.message": message})
            raise
        set_content(span, "output.value", result if result is not None else [])
        if isinstance(result, dict) and result.get("error"):   # a failure inside a 200
            span.set_status(Status(StatusCode.ERROR, redact(str(result["error"]))[:300]))
        return result

with task_span("visa_question", session_id=conversation_id, request=user_message) as root:
    answer = run_agent(user_message)          # model spans and traced_tool(...) calls nest here
    set_content(root, "output.value", answer)
    root.set_attribute("app.decision", answer["decision"])
```

TypeScript, same shape with `@opentelemetry/api`. `startActiveSpan` makes the span the parent
of everything opened inside it:

```ts
import { SpanStatusCode, trace, type Span } from "@opentelemetry/api";

const tracer = trace.getTracer("travel-assistant");

/** Secrets and emails out of any text bound for a span: content, error messages. */
const redact = (text: string) =>
  text
    .replace(/\b(sk|pk|rk)-[A-Za-z0-9_-]{16,}\b/g, "[secret]")
    .replace(/\bBearer\s+[A-Za-z0-9._~+/=-]{16,}/g, "Bearer [secret]")
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, "[email]");

/** A failure as span status and one exception event, with its text redacted. */
const recordFailure = (span: Span, err: unknown) => {
  const message = redact(String(err instanceof Error ? err.message : err)).slice(0, 300);
  span.setStatus({ code: SpanStatusCode.ERROR, message });
  span.recordException({ name: err instanceof Error ? err.name : "Error", message });
};

/** Every content write goes through here: redacted and capped, never throws. */
const setContent = (span: Span, key: string, value: unknown) => {
  try {
    const text = redact(typeof value === "string" ? value : JSON.stringify(value));
    if (text.length > 1_000_000) span.setAttribute(`${key}.truncated`, true); // only when cut
    span.setAttribute(key, text.slice(0, 1_000_000));
  } catch (err) {
    console.warn(`tracing: could not record ${key}`, err);
  }
};

/** A tool call with its input, its full output, and explicit empty or failed results. */
export const tracedTool = <T>(name: string, input: unknown, fn: () => Promise<T>) =>
  tracer.startActiveSpan(
    name,
    { attributes: { "gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": name } },
    async (span) => {
      setContent(span, "input.value", input);
      try {
        const result = await fn();
        setContent(span, "output.value", result ?? []);
        const error = (result as { error?: unknown } | null)?.error;
        if (error) recordFailure(span, error); // a failure inside a 200
        return result;
      } catch (err) {
        recordFailure(span, err);
        throw err;
      } finally {
        span.end();
      }
    },
  );

/** One trace per task: the root span carries the request, the ids and the answer. */
export const handleQuestion = (sessionId: string, question: string) =>
  tracer.startActiveSpan("visa_question", async (root) => {
    root.setAttribute("session.id", sessionId);
    setContent(root, "input.value", question);
    try {
      const answer = await runAgent(question); // model spans and tracedTool(...) calls nest here
      setContent(root, "output.value", answer);
      root.setAttribute("app.decision", answer.decision);
      return answer;
    } catch (err) {
      recordFailure(root, err);
      throw err;
    } finally {
      root.end();
    }
  });
```

Longer versions (prompt hashing, feedback spans with links, `traceparent` across a job queue):
https://github.com/glassray/good-agent-tracing/tree/main/references.

## 4 · Rules of thumb

- **Record in full, then trim repetition.** Never trim evidence by default: excerpts cut off
  exactly the sentence that explains a mistake.
- **Same task, same trace. New task, new trace plus a link.**
- **Use the system's real ids**, never ids derived from the data.
- **Don't invent attribute names when a standard one exists**: OpenTelemetry semantic
  conventions (`session.id`, `user.id`, `service.version`, `gen_ai.*`), OpenInference
  (`input.value`, `output.value`) for content, and an `app.` prefix for the rest.
- **Don't change the agent's behaviour.** Tracing is read-only: no new retries, no changed
  prompts, no extra model calls.
- **Ask before sending data somewhere new.** No backend chosen: a console or local exporter,
  then ask.
- **Never `git commit` or `git push`**, and never hardcode a key: leave the changes for the
  person to review, read keys from the environment.
