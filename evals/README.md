# Evaluations

Scenarios a skill was shaped against: a request a person might type, and what a good run does.
They follow the structure in Anthropic's skill authoring guide. Nothing here runs by itself:
a scenario is run by giving a fresh agent the skill and a Glassray project that holds the data
it names, then reading its replies and tool calls against `expected_behavior`.

- `glassray-investigate.json`: four scenarios for `glassray-investigate`. They were run on Haiku,
  Sonnet and Opus against a seeded project with booking traces, an MCP server whose
  `insert_instance` tool fails (already tracked as an issue, its signals linked) and whose
  `export_frame` tool times out (not tracked).

Before changing a skill, run its scenarios on the current text first, so you know what the
change fixes and what it must not break. Add a scenario for each new failure you see.
