# Glassray agent plugin

Set up tracing, investigate traces, create and calibrate custom evaluators, test fixes and write their pull requests with [Glassray](https://glassray.ai).
The plugin bundles seven [Agent Skills](https://agentskills.io) and connects your coding agent to your Glassray workspace over MCP.

## Skills included

- **Set up tracing.** Connect the tracing in your repo, the Glassray SDK or a tool that already holds your traces, and verify that a test trace reaches Glassray. [Setup skill](plugins/glassray/skills/glassray-setup-tracing/SKILL.md)
- **Trace your agent well.** Add, audit or fix the spans your agent records, so a person or an LLM judge can see what it did and where it went wrong. Works with any OpenTelemetry backend. [Agent tracing skill](plugins/glassray/skills/good-agent-tracing/SKILL.md)
- **Investigate.** Choose a flow, customer or behavior to explore, inspect cases locally, and turn selected findings into issues. Where your MCP server is connected to Glassray, it also covers the sessions of agents using it and what users and agents said about that work. [Investigation skill](plugins/glassray/skills/glassray-investigate/SKILL.md)
- **Create an evaluator.** Use evidence from traces to draft and test an evaluator for an issue. [Creation skill](plugins/glassray/skills/glassray-create-evaluator/SKILL.md)
- **Calibrate an evaluator.** Test the draft on sampled traces, resolve edge cases, and check how consistently it behaves. [Calibration skill](plugins/glassray/skills/glassray-calibrate-evaluator/SKILL.md)
- **Test a fix.** Replay stored traces through your code at production's commit and at the fix, judge both with the issue's evaluator, and record the result. [Fix-testing skill](plugins/glassray/skills/glassray-test-fix/SKILL.md)
- **Write the pull request for a fix.** Describe a tested fix so the people who review and release it can decide from the description: the rate today, what the change does, what it costs, the results and the rollout. [Pull request skill](plugins/glassray/skills/glassray-write-fix-pr/SKILL.md)

## Install the plugin

### Claude Code

```bash
claude plugin marketplace add glassray/agent-plugin
claude plugin install glassray@glassray-skills
```

Then sign in to Glassray. Either way your browser opens:

- **Let your agent do it.** Paste this into Claude Code on your own computer (not Claude Code on the web):
  `npx @glassray/cli@latest setup`
  Setup finds the plugin's connection, opens the sign-in page and tells you when you are connected.
- **Do it yourself.** Start a new session, run `/mcp`, select `plugin:glassray:glassray` and sign in. `/mcp` is typed by you: an agent cannot run it.

Setup needs Claude Code 2.1.186 or newer and says so if yours is older (`claude update`).

### Codex

```bash
codex plugin marketplace add glassray/agent-plugin
codex plugin add glassray@glassray-skills
```

Start a new session and sign in to Glassray when prompted.

Try “Set up Glassray tracing for this repo.” If your traces are already flowing, try “Draft a Glassray evaluator for ISS-123,” using an issue number from your workspace. See the [plugin guide](plugins/glassray/README.md) for how to update the plugin or resume calibration.

## Install tracing on its own

The standalone install includes the two tracing skills: setup and agent tracing. Use it to send traces, add or improve your agent's spans, or troubleshoot an exporter. [OpenTelemetry setup guide](https://glassray.ai/docs/otlp-ingestion)

Use the `skills` CLI with agents that support Agent Skills.

```bash
npx skills add glassray/agent-plugin --skill glassray-setup-tracing --skill good-agent-tracing
```

In Claude Code, you can also install it from the marketplace.

```bash
claude plugin marketplace add glassray/agent-plugin
claude plugin install glassray-tracing@glassray-skills
```

You can also give your agent the [setup skill as a single file](https://glassray.ai/SKILL.md).

If you installed the earlier standalone `glassray-otel` plugin, run `claude plugin uninstall glassray-otel@glassray-skills`, then install `glassray-tracing` as above.

## Contributing

See [AGENTS.md](AGENTS.md) for the layout and the rules a skill here has to follow. Every push
runs the Agent Skills reference validator and checks every link in every skill.

MIT - see [LICENSE](LICENSE).

## Store packages

Cursor uses the full [Glassray plugin](plugins/glassray/README.md#cursor). The ChatGPT
directory package uses the same MCP server and OAuth configuration. It contains only
the manifest, server configuration and icon. Coding skills rely on tools outside the
read-only ChatGPT catalog.

From the repository root, run `python3 scripts/package-chatgpt.py` with Python 3.
The script writes a versioned ZIP in the current directory and refuses to overwrite
an existing archive. Keep the ZIP out of Git. Verify the metadata, sign-in and available
tools in the developer portal before submitting.
