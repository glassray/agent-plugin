---
name: glassray-setup-tracing
description: "Set up tracing for an AI agent and confirm that a test trace reaches Glassray. Use when asked to send traces to Glassray, install the Glassray SDK (@glassray/tracing), connect an OpenTelemetry / OTLP exporter or Collector, set up tracing for the Vercel AI SDK, Strands Agents, Google ADK, Pydantic AI, OpenLLMetry, OpenInference, or OpenLIT, connect traces already in Langfuse, LangSmith, PostHog or Better Stack, tag traces with glassray.customer / glassray.agent / glassray.flow, or troubleshoot traces that are missing."
license: MIT
metadata:
  author: glassray
  version: "0.4.0"
  homepage: "https://glassray.ai/docs/otlp-ingestion"
---

# Set up tracing for Glassray

This skill gets an agent's traces into Glassray, tags them so the product can slice them, and
proves they arrived. There are three ways in, and the repo decides which (§3):

- **OpenTelemetry.** Glassray reads standard OTel traces. An app that already emits spans -
  through the OTel SDK, an agent framework, a GenAI instrumentation library, or a Collector -
  points its exporter at one endpoint. No Glassray library is required.
- **The Glassray SDK** (`@glassray/tracing`, TypeScript / JavaScript) for an agent with no
  tracing yet: one wrapper around each task (request, job or chat turn), no OTel setup.
- **Connecting a tool that already holds the traces** (Langfuse, LangSmith, PostHog, Better
  Stack): Glassray pulls them, with no code change.

What the spans should contain beyond Glassray's tags (one trace per task, every tool's output,
RAG chunks, failures, versions, redaction) is the `good-agent-tracing` skill. Load it when you
add spans the repo doesn't have yet, or when the person asks for better traces, not just for
traces in Glassray. Without the plugin, read it with the MCP server's `get_skill`, or from
https://github.com/glassray/good-agent-tracing.

## 1 · Ground rules

- Use this workflow when the user asks to set up or fix tracing, or accepts an offer to do so.
- Explain in plain language what tracing the repo already has, where traces will go, and how you will verify that they arrived.
- Confirm the intended Glassray project before creating a source or sending a test trace.
- **Never `git commit` or `git push`.** Leave changes uncommitted for the human to review.
- **Never hardcode the key.** It lives in the environment as `GLASSRAY_API_KEY` (or the
  OTel `OTEL_EXPORTER_OTLP_HEADERS` var); never in source or a committed file.
- **Change the exporter, not the instrumentation.** Reuse the tracer provider, processors
  and instrumentations the repo already has. Add or repoint one exporter; don't rewire.
  When spans have to be added (no tracing yet, or steps nobody records), follow
  `good-agent-tracing` for what they carry.
- **Don't invent.** Every endpoint, attribute and option below is checked against the
  shipped ingest code. Anything else: read the docs first (§10).

## 2 · The endpoint

```
POST https://app.glassray.ai/api/public/otel/v1/traces
Authorization: Bearer <key with traces:write>
Content-Type: application/x-protobuf   or   application/json     (gzip accepted)
```

- OTLP over **HTTP** only. **gRPC is not supported** - an exporter pointed at a `:4317`-style
  gRPC target never connects. Both encodings are first-class; most SDKs default to protobuf,
  the Node `exporter-trace-otlp-http` package sends JSON. Neither needs configuring.
- **Getting the key:** the user adds an **OpenTelemetry** source under **Settings → Sources**
  in Glassray; the key is shown once. If you're connected to the Glassray MCP server (§9)
  with an `mcp:write` key, `connect_otlp_source` creates the source and returns the key
  once (a retry returns `existing: true` without it). One source per environment - the
  key decides which project a trace lands in; no attribute does.

## 3 · Find the starting point

Read the repo before writing anything. What you find decides the section:

| In the repo                                                                              | Do                                                                               | Section |
| ---------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | ------- |
| An OTel SDK already set up (`TracerProvider`, `NodeSDK`, `OpenTelemetry::SDK.configure`) | Add or repoint one OTLP/HTTP exporter                                            | §4      |
| An OTel-native agent framework - Vercel AI SDK, Strands Agents, Google ADK, Pydantic AI  | Set the exporter env vars, plus the framework's one-liner                        | §5      |
| A GenAI instrumentation library - OpenLLMetry, OpenInference, OpenLIT                    | Point its exporter at the endpoint                                               | §5      |
| An OpenTelemetry Collector                                                               | Add an `otlphttp/glassray` exporter to its pipeline                              | §5      |
| Deployed on Vercel                                                                       | A Trace Drain, or the env vars                                                   | §5      |
| Langfuse / LangSmith / PostHog / Better Stack already tracing the agent                  | Ask the person which way: alongside, connect, or replace                         | §3.1    |
| No tracing at all, TypeScript / JavaScript                                               | The Glassray SDK, `@glassray/tracing`                                            | §3.3    |
| No tracing at all, any other language                                                    | The stock OTel SDK, configured as in §4, spans per `good-agent-tracing`          | §4      |

A repo can match two rows: Langfuse, for one, often runs on the repo's own OTel provider.
Then the existing-tool row wins: ask first (§3.1). Whatever the path, §6 (tags) and §8 (verify)
are not optional.

### 3.1 · The repo already sends traces to another tool

Don't pick for the person. Say in plain words what you found (which tool, where it is set up,
and what else owns tracing, such as Sentry), then offer three ways, recommend one, and wait:

1. **Add Glassray alongside it.** One more exporter on the provider the tool already uses (§4);
   the tool keeps working. Live traces, no history, needs a deploy. Recommend this when the
   tool's spans go through an OTel provider in this repo. If another library owns the global
   provider (Sentry often does in production), only spans that go through the provider you add
   to reach Glassray: say which ones will. Langfuse's SDKs (`LangfuseSpanProcessor`,
   `@langfuse/langchain`, Python `langfuse`) write no `gen_ai.*` keys; Glassray reads their
   `langfuse.*` keys instead (model, usage, cost, input/output, trace metadata), so nothing
   needs re-tagging. Langfuse's `mask` option runs inside its own processor: don't rely on it
   to redact what the Glassray exporter sends.
2. **Connect the tool.** No code change: Glassray reads the traces from the tool (§3.2).
   Recent history arrives within minutes, then new traces about every 5 minutes. It depends on
   the tool staying in place and its keys staying valid. Recommend this when the tool is not
   on OTel in this repo (LangSmith's `traceable`, PostHog's LLM analytics).
3. **Replace it.** Remove the tool and set up Glassray in its place. Only when the person asks
   to drop the tool.

### 3.2 · Connect an existing tool

The person types the tool's keys into Glassray themselves; you never ask for them in chat and
never read them from a `.env` to send anywhere.

1. **Find the settings that are not secret** in the repo's config: the tool's host (for example
   `LANGFUSE_BASE_URL`, `LANGSMITH_ENDPOINT`, `POSTHOG_HOST`) and its project (LangSmith project
   name, PostHog project id, Better Stack source table). Each environment usually has its own
   keys and project: ask which one to connect.
2. **Get the connect link:** call `connect_pull_source` with `provider` and those fields
   (`host_url`, `project_name` / `project_id` / `source_table`) and **no keys**. It saves
   nothing and returns `connect_url`, a page in Glassray with that tool's form open and those
   fields filled in. `left_out` says what it could not fill in: only a provider's cloud regions
   go in a link, so the person types a self-hosted host themselves.
3. **Open it and print it.** Run `open "<url>"` (macOS) or `xdg-open "<url>"` (Linux), quoted
   because the link has `&` in it, and also put
   the link in your reply: on a remote or SSH session the browser is on another machine. The
   person enters the keys, presses **Test connection**, and saves. Without the MCP server, send
   them to the tool's tile under Settings → Sources instead.
4. **Wait for the source:** poll `get_setup_status` until it lists the source, then until traces
   arrive. The first sync brings in the history the person picked on the form (7 days by
   default); if the tool has no traces in that window, run the agent once.
5. **Check the tags (§6) on a pulled trace.** Glassray reads them from the tool's trace metadata
   (`glassray.customer`, or `customer_id` / `tenantId`) and the user from the tool's user id
   field. If they are missing, offer the small change on the tool's side that sets them:
   https://glassray.ai/docs/sdk-metadata. No Glassray code goes in the repo.
6. **Filters are optional and come last:** only some trace names, or certain customers, once
   traces flow (https://glassray.ai/docs/traces).

### 3.3 · The Glassray SDK (TypeScript / JavaScript, no tracing yet)

`@glassray/tracing` has no runtime dependencies (Node 18 or later) and needs no OTel setup.
It sends the same OTLP the endpoint in §2 takes, so §6 to §8 still apply. Prefer OTel (§4)
when the repo already has a provider, so there is one tracing stack, not two.

1. **Install** with the repo's package manager: `pnpm add @glassray/tracing` (or npm / yarn).
2. **The key** comes from an OpenTelemetry source, as in §2, and goes in the environment as
   `GLASSRAY_API_KEY`. `GLASSRAY_ENDPOINT` points the SDK at another instance (default
   `https://app.glassray.ai`).
3. **Wrap the task**, not the process: one `glassray.trace(...)` per request, job or chat
   turn, with each model call in `t.llm` and each tool in `t.tool`:

   ```ts
   import { Glassray } from "@glassray/tracing";

   const glassray = new Glassray({ agent: "support-agent", version: process.env.GIT_SHA });

   const reply = await glassray.trace(
     "handle-ticket",
     { customer: ticket.customerId, userId: ticket.userId, sessionId: ticket.conversationId, flow: "refunds" },
     async (t) => {
       t.setInput(ticket.message); // the trace can't see the callback's variables: pass inputs
       const docs = await t.tool("search-kb", { input: ticket.message }, () => searchKb(ticket.message));
       const req = request(ticket, docs);
       return await t.llm("draft-reply", { model: "claude-sonnet-4-6", provider: "anthropic", input: req }, () =>
         anthropic.messages.create(req),
       );
     },
   );
   ```

   The SDK can't see what a callback closes over, so pass each step's input: `t.setInput` on
   the trace, `input` on `t.tool` and `t.llm`. Return the provider's full response from `t.llm`
   so the SDK reads the token usage, and
   pass the provider's canonical model id so the cost can be priced. Per-trace metadata
   (`customer`, `userId`, `sessionId`, `flow`, `attributes`) sets Glassray's tags (§6).
4. **Flush on short-lived runtimes.** A trace is sent when its root settles, from a queue that
   never holds the process open: a long-lived server needs nothing; Vercel needs
   `waitUntil(glassray.flush())`, AWS Lambda `await glassray.flush()` before returning.
5. **Privacy** is on by default for secret-shaped keys; `redact`, `GLASSRAY_HIDE_INPUTS` /
   `GLASSRAY_HIDE_OUTPUTS` cover the rest (https://glassray.ai/docs/sdk-privacy).

Options and the full API: https://glassray.ai/docs/sdk-quickstart and
https://glassray.ai/docs/sdk-configuration.

## 4 · Point the exporter at Glassray

**Environment variables - the universal route.** Every OTel SDK and most frameworks read
these; the exporter needs no code changes:

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT="https://app.glassray.ai/api/public/otel"   # base URL - the SDK appends /v1/traces
export OTEL_EXPORTER_OTLP_HEADERS="Authorization=Bearer $GLASSRAY_API_KEY"
```

Or the signal-specific form, which is used as-is (no path appended):

```bash
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT="https://app.glassray.ai/api/public/otel/v1/traces"
```

Don't set both to different values. `OTEL_EXPORTER_OTLP_PROTOCOL` may be `http/protobuf`
(the default) or `http/json`; never `grpc`. Python and Ruby ignore the JSON setting and
send protobuf regardless - that's fine.

**Explicit exporter - when the repo configures its exporter in code.** Add to the existing
provider rather than creating a second one:

```python
# pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

provider = TracerProvider(resource=Resource.create({
    "service.name": "support-bot",
    "glassray.agent": "support-bot",
}))
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(
    endpoint="https://app.glassray.ai/api/public/otel/v1/traces",     # full traces URL in code
    headers={"Authorization": f"Bearer {os.environ['GLASSRAY_API_KEY']}"},
)))
trace.set_tracer_provider(provider)   # load-bearing: without it the global tracer is a no-op
```

```ts
// npm i @opentelemetry/api @opentelemetry/sdk-trace-node @opentelemetry/exporter-trace-otlp-proto @opentelemetry/resources
import { BatchSpanProcessor, NodeTracerProvider } from "@opentelemetry/sdk-trace-node";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-proto";
import { resourceFromAttributes } from "@opentelemetry/resources";

export const provider = new NodeTracerProvider({
  resource: resourceFromAttributes({
    "service.name": "support-bot",
    "glassray.agent": "support-bot",
  }),
  spanProcessors: [
    new BatchSpanProcessor(
      new OTLPTraceExporter({
        url: "https://app.glassray.ai/api/public/otel/v1/traces",
        headers: { Authorization: `Bearer ${process.env.GLASSRAY_API_KEY}` },
      }),
    ),
  ],
});
provider.register();
```

Ruby is the same shape with the stock `opentelemetry-exporter-otlp` gem
(`OpenTelemetry::Exporter::OTLP::Exporter.new(endpoint:, headers:)` inside
`OpenTelemetry::SDK.configure`). Go, Java and .NET: the stock OTLP/HTTP exporter with the env
vars above. Full per-language setup: https://glassray.ai/docs/otlp-ingestion.

## 5 · Frameworks, instrumentation libraries, Collector

All of these ride on an OTel provider. Configure the exporter as in §4; then apply the one
framework-specific detail below. **None of them set Glassray's tags** - §6 still applies.

- **Vercel AI SDK.** Two routes. _On Vercel (Pro / Enterprise):_ the user creates a **Vercel**
  source under Settings → Sources, which shows the endpoint URL and one
  `Authorization: Bearer …` header line; in Vercel, **Team Settings → Drains → Add Drain →
  Traces**, Custom Endpoint, **Encoding: JSON**, paste both, Test, Create. Register OTel once
  in `instrumentation.ts` with `registerOTel({ serviceName })` from `@vercel/otel`. _Anywhere
  else (or Hobby plan):_ the §4 env vars in the project with
  `OTEL_EXPORTER_OTLP_PROTOCOL="http/json"`. Either way, enable telemetry on each call:
  `experimental_telemetry: { isEnabled: true, functionId: "handle-ticket", metadata: { customer, agent, flow, userId } }` -
  Glassray reads those `metadata` keys (as `ai.telemetry.metadata.*`) as its tags. On the newer
  `@ai-sdk/otel` + `telemetry:` API spans are standard `gen_ai.*`; tag via resource
  attributes (`OTEL_RESOURCE_ATTRIBUTES=glassray.agent=support-bot`) and root-span attributes.
  **AI routes must run on the Node runtime** - spans from the Edge runtime never reach a
  drain. Details and troubleshooting: https://glassray.ai/docs/vercel.
- **Strands Agents (Python).** Set the §4 env vars, then before running the agent:
  `from strands.telemetry import StrandsTelemetry; StrandsTelemetry().setup_otlp_exporter()`
  (it builds a `BatchSpanProcessor` + `OTLPSpanExporter` from the env vars). Spans carry
  `gen_ai.*`. Per-run tags go on the agent span via `Agent(trace_attributes={...})`.
- **Google ADK (Python).** ADK does not register a provider itself. Set
  `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` (the full traces URL), `OTEL_EXPORTER_OTLP_HEADERS`,
  `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES=glassray.agent=<name>`, then call
  `maybe_set_otel_providers()` from `google.adk.telemetry.setup` before creating the agent.
- **Pydantic AI.** `Agent.instrument_all()` (or `InstrumentationSettings(tracer_provider=…)`
  on one agent) emits `gen_ai.*` spans into whichever provider is registered - configure that
  provider per §4 (env vars or code).
- **OpenLLMetry (Traceloop).** Python: `Traceloop.init(app_name="…",
api_endpoint="https://app.glassray.ai/api/public/otel", headers={"Authorization": f"Bearer {key}"})`;
  Node: `Traceloop.initialize({ appName, baseUrl, headers })`. Give it the **base** URL - it
  appends `/v1/traces`. Env alternative: `TRACELOOP_BASE_URL`, `TRACELOOP_HEADERS=Authorization=Bearer%20<key>`.
- **OpenLIT.** `openlit.init(otlp_endpoint="https://app.glassray.ai/api/public/otel",
otlp_headers={"Authorization": f"Bearer {key}"})`, or just `openlit.init()` with the §4 env vars.
- **OpenInference (Arize instrumentors).** They add spans to the provider you give them:
  build the provider per §4, then `<X>Instrumentor().instrument(tracer_provider=provider)`.
- **OpenTelemetry Collector.** Add an exporter and fan out; the app sends to the Collector
  with no key:

  ```yaml
  exporters:
    otlphttp/glassray:
      traces_endpoint: https://app.glassray.ai/api/public/otel/v1/traces
      headers:
        Authorization: "Bearer ${env:GLASSRAY_API_KEY}"
  service:
    pipelines:
      traces:
        exporters: [otlphttp/glassray, otlphttp/other-tool]
  ```

  `otlphttp`, not the gRPC `otlp` exporter. Keep the `batch` processor.

## 6 · Tag and shape the spans - what Glassray reads

Tags drive every breakdown, filter and cost view; a missing one fails **silently** (the trace
lands and looks fine, the dashboards quietly stop slicing). Treat this as part of wiring.
This section is what Glassray reads. Which spans to create and what each records (tool
outputs, RAG chunks, failures, versions) is in `good-agent-tracing`.

| Attribute                                                 | Set on        | What it's for                                                                |
| --------------------------------------------------------- | ------------- | ---------------------------------------------------------------------------- |
| `glassray.agent` (and `service.name`)                     | Resource      | Which agent sent the trace - fixed per process                               |
| `glassray.customer`                                       | Root span     | Whose run it was - your customer / tenant id, varies per run                 |
| `glassray.flow`                                           | Root span     | Optional hint for which flow the run belongs to                              |
| `user.id`, `session.id`                                   | Root span     | The end user; the conversation the turn belongs to                           |
| `input.value`, `output.value`                             | Root span     | What the run was asked and what it answered                                  |
| `gen_ai.operation.name`                                   | Each LLM span | Marks an LLM call (`chat`); `execute_tool` + `gen_ai.tool.name` for tools    |
| `gen_ai.provider.name`, `gen_ai.request.model`            | Each LLM span | Provider and the model to price at (`gen_ai.response.model` is the fallback) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Each LLM span | Token counts → cost                                                          |
| `gen_ai.input.messages`, `gen_ai.output.messages`         | Each LLM span | Prompt and response (JSON strings)                                           |

Rules that matter:

- **Root-span attributes override resource attributes** of the same name. Put what's fixed
  per process on the resource and what varies per run on the root span. Env vars and a
  Collector can only set resource-level values - per-run `glassray.customer` needs code.
- Any other **scalar attribute on the root span or resource** (`ticket_id`, `region`, …)
  becomes a filter in the Traces view - up to 48 per trace, values ≤ 256 chars. Child-span
  attributes and OTel namespaces (`http.*`, `service.*`) don't.
- Use **stable ids or slugs**, never display names: values are matched exactly.
- Prompt-cache tokens: Anthropic-style `gen_ai.usage.cache_read_input_tokens` /
  `cache_creation_input_tokens` are counted _beside_ `input_tokens`; OpenAI-style
  `gen_ai.usage.cached_input_tokens` is counted _inside_ it. Emit one convention per span.
  A known USD cost goes in `glassray.usage.cost` and wins over the estimate.
- Also recognised, no work needed: `gen_ai.system` (older provider spelling), the AI SDK's
  `ai.usage.*`, the Langfuse SDKs' `langfuse.observation.*` keys and their trace metadata
  (`langfuse.trace.metadata.customer_id` reads as `customer_id`), and `customer_id` / `tenantId` /
  `merchantId` on traces migrating from another tool. `environment` /
  `deployment.environment.name` are ignored - the key selects the project.

A root span and one LLM span, in Python (the same names in every language):

```python
with tracer.start_as_current_span("handle-ticket", attributes={
    "glassray.customer": ticket.customer_id,
    "glassray.flow": "refunds",
    "user.id": ticket.user_id,
    "session.id": ticket.conversation_id,
    "input.value": ticket.message,
}) as root:
    with tracer.start_as_current_span("draft-reply", attributes={
        "gen_ai.operation.name": "chat",
        "gen_ai.provider.name": "anthropic",
        "gen_ai.request.model": "claude-sonnet-4-6",
        "gen_ai.input.messages": json.dumps(messages),
    }) as llm:
        response = anthropic.messages.create(model="claude-sonnet-4-6", max_tokens=1024, messages=messages)
        llm.set_attributes({
            "gen_ai.usage.input_tokens": response.usage.input_tokens,
            "gen_ai.usage.output_tokens": response.usage.output_tokens,
            "gen_ai.output.messages": json.dumps([{"role": "assistant", "content": response.content[0].text}]),
        })
    root.set_attribute("output.value", response.content[0].text)
```

Nested spans need no parent passed in - a span started while another is active becomes its
child. Full attribute list incl. cost: https://glassray.ai/docs/reference/trace-attributes.

## 7 · Delivery - make sure the spans actually leave

- **Flush before exit.** `BatchSpanProcessor` holds spans until size/time triggers. Node:
  `await provider.shutdown()` at exit, `await provider.forceFlush()` at the end of a serverless
  invocation. Python: `provider.shutdown()` (the Python SDK also shuts down at interpreter
  exit by default). Ruby: `OpenTelemetry.tracer_provider.shutdown`. Frameworks that build the
  provider for you (Strands, ADK) still need this on short-lived processes.
- **Spans of one trace split across requests are merged** on ingest, and re-sending the same
  spans is idempotent - the default batch processor is safe, and retries are safe.
- **Source filters are evaluated per request.** A request that carries only child spans is
  matched on a child's name, so a filter on the trace name can drop those spans before the
  root arrives. Add filters after traces flow, or use the descendant ("any span") scope.
- Limits: a request over **32 MB** is rejected (`413`); a single trace over **16 MiB** is
  skipped while the rest of the batch is stored. Vercel truncates span attributes over ~1 MB.

## 8 · Verify before you call it done

1. **Smoke-test the endpoint and key with a raw request** - it isolates the SDK from the
   network path and tells you which problem you have:

   ```bash
   TRACE_ID=$(openssl rand -hex 16); SPAN_ID=$(openssl rand -hex 8); NOW=$(date +%s)000000000
   curl -sS -o /dev/null -w '%{http_code}\n' -X POST "https://app.glassray.ai/api/public/otel/v1/traces" \
     -H "Authorization: Bearer $GLASSRAY_API_KEY" -H "Content-Type: application/json" \
     -d "{\"resourceSpans\":[{\"resource\":{\"attributes\":[{\"key\":\"service.name\",\"value\":{\"stringValue\":\"smoke-test\"}},{\"key\":\"glassray.agent\",\"value\":{\"stringValue\":\"smoke-test\"}}]},\"scopeSpans\":[{\"scope\":{\"name\":\"smoke-test\"},\"spans\":[{\"traceId\":\"$TRACE_ID\",\"spanId\":\"$SPAN_ID\",\"name\":\"smoke-test\",\"kind\":1,\"startTimeUnixNano\":\"$NOW\",\"endTimeUnixNano\":\"$NOW\",\"attributes\":[{\"key\":\"glassray.customer\",\"value\":{\"stringValue\":\"smoke\"}}],\"status\":{\"code\":1}}]}]}]}"
   ```

   `200` = key and endpoint are right; go look for the `smoke-test` trace. Anything else, see
   the error table below.

2. **Run the app once with test input** so it produces a trace, then confirm it arrived **with its tags**:
   the **Traces** view in Glassray (the source flips to _Connected_), or over MCP (§9)
   `get_setup_status` → `list_traces` → `get_trace` and read the tags on the trace.
3. **Nothing arrived?** Turn on the OTel SDK's own diagnostics (`OTEL_LOG_LEVEL=debug`, or a
   console span exporter alongside the OTLP one) and read the exporter's status code:

   | Code              | Meaning                                                                                      |
   | ----------------- | -------------------------------------------------------------------------------------------- |
   | `400`             | Body isn't valid OTLP for its `Content-Type`, or bad gzip                                    |
   | `401`             | Key missing or invalid - check the env var reaches the process, and the header spelling      |
   | `403`             | Key lacks `traces:write`, the source is **disabled**, or ingest is suspended for the org     |
   | `404`             | Almost always a doubled path: `OTEL_EXPORTER_OTLP_ENDPOINT` set to the full `/v1/traces` URL |
   | `413`             | Request over 32 MB - batch smaller                                                           |
   | `415`             | Wrong `Content-Type` / `Content-Encoding` - gRPC exporter, or a non-gzip encoding            |
   | `503`             | Temporary; retry is safe                                                                     |
   | no request at all | Process exited before flush (§7); a gRPC exporter that never connected; Vercel Edge runtime  |

   Full checklist: https://glassray.ai/docs/sdk-troubleshooting.

## 9 · After traces land

Use the existing Glassray MCP connection to find and analyze the traces. The Glassray plugin
includes this connection. If you installed the skill on its own and need to connect your client,
follow https://glassray.ai/docs/mcp-server. Headless clients use an MCP key from
**Settings → API keys → MCP access**. The `traces:write` key is for sending traces.

## 10 · Reading the docs

- https://glassray.ai/docs/otlp-ingestion - the endpoint, per-language setup, what Glassray reads.
- https://glassray.ai/docs/sdk-quickstart - the Glassray SDK; also sdk-reliability for serverless.
- https://glassray.ai/docs/reference/trace-attributes - the full attribute list, usage and cost conventions.
- https://glassray.ai/docs/vercel - Trace Drains and the AI SDK.
- https://glassray.ai/docs/traces - sources, filters, and how pulled and pushed traces meet.
- https://glassray.ai/docs/llms.txt (index) · https://glassray.ai/docs/llms-full.txt (everything).
- Docs-search MCP, unauthenticated: `claude mcp add --transport http glassray-docs https://glassray.ai/docs/mcp`
