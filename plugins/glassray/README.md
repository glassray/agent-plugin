# Glassray plugin

Set up tracing, investigate traces, create and calibrate custom evaluators, test fixes and write their pull requests from Claude Code, Cursor or Codex. The plugin connects your agent to Glassray over MCP.

## Installation

### Claude Code

```bash
claude plugin marketplace add glassray/agent-plugin
claude plugin install glassray@glassray-skills
```

Then sign in to Glassray in your browser. To have your agent do it, paste this into Claude Code on your own computer: `npx @glassray/cli@latest setup` To do it yourself, start a new Claude Code session, run `/mcp`, select `plugin:glassray:glassray`, and sign in. An agent cannot run `/mcp` for you.

### Codex

```bash
codex plugin marketplace add glassray/agent-plugin
codex plugin add glassray@glassray-skills
```

Start a new Codex session and sign in to Glassray when prompted. In the desktop app, you can also install **glassray** from **Glassray** in the Plugins directory after adding the marketplace.

### Cursor

Sign in to a Glassray project with traces. For a local install, copy this folder's contents
to an empty `~/.cursor/plugins/local/glassray/` directory. Check that `plugin.json` sits
directly inside it. In the command palette run **Developer: Reload Window**. Under **Customize**
check that Glassray has seven skills and one MCP server. In MCP settings choose **Connect**
next to Glassray, sign in through the browser and select your project.

Try “List my Glassray projects” and “Show the last two traces in this project.”
If the plugin is missing, check the folder layout and whether your organization allows
local plugins. If sign-in fails, reconnect in MCP settings. Send setup questions to
founders@glassray.ai without keys or trace data.

## Update

The marketplace ID is still `glassray-skills`, so existing installs use the same update commands.

- **Claude Code** — run `claude plugin marketplace update glassray-skills`, then `claude plugin update glassray@glassray-skills`.
- **Codex** — run `codex plugin marketplace upgrade glassray-skills`, then `codex plugin add glassray@glassray-skills`.

## Try it

- “Help me investigate our recent traces. What flows or companies could we look at?”
- “Set up Glassray tracing for this repo.” The agent checks the tracing you already have and verifies a test trace in Glassray.
- “Draft a Glassray evaluator for ISS-123.” Use an issue number from your Glassray workspace.
- “Resume calibration for ISS-123/E1.” Use the reference for your evaluator.
- “Test my fix on this branch for ISS-123.” The agent replays stored traces at production's commit and at your branch, judges both and records a fix test.
- “Write the PR description for the ISS-123 fix.” The agent reads the issue, the fix test and the branch, and drafts a description the reviewers can release from.

Local evaluator checks and replays require Node.js and `npx`; replays also need `git`. See the [Glassray MCP setup guide](https://glassray.ai/docs/mcp-server) to connect an API key or another client.
