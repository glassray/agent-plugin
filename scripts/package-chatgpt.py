"""Build the read-only ChatGPT package from the shared plugin without coding-agent skills."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

source = Path(__file__).resolve().parents[1] / "plugins" / "glassray"
manifest = json.loads((source / "plugin.json").read_text())
description = (
    "Compare recent AI agent runs by status, timing and step sizes in a connected Glassray "
    "project. Check issue status and find the runs linked to an issue number. "
    "This connection is read-only. Open Glassray for trace contents or changes."
)
manifest["description"] = description
manifest["extensions"]["com.openai"]["interface"].update(
    shortDescription="Compare AI agent runs",
    longDescription=description,
    defaultPrompt=[
        "Which Glassray projects can I use?",
        "Compare the status and duration of my two most recent Glassray runs.",
        "Which Glassray issues have the most examples on the first page?",
    ],
)

# OpenAI requires a per-server extension that the portable MCP schema rejects.
# Keep it out of the manifest consumed by Cursor and other generic clients.
mcp = json.loads((source / "mcp.json").read_text())
mcp["mcpServers"]["glassray"]["extensions"] = {
    "com.openai": {
        "auth": {
            "type": "oauth",
            "authorizationUrl": "https://app.glassray.ai/api/mcp-oauth/authorize",
            "tokenUrl": "https://app.glassray.ai/api/public/oauth/token",
            "registrationUrl": "https://app.glassray.ai/api/public/oauth/register",
            "client": {"mode": "dcr"},
        }
    }
}

# An explicit file list keeps credentials, development files and previous builds out.
output = Path(f"glassray-chatgpt-{manifest['version']}.zip")
with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
    archive.writestr("plugin.json", json.dumps(manifest, indent=2) + "\n")
    archive.writestr("mcp.json", json.dumps(mcp, indent=2) + "\n")
    archive.write(source / "assets/icon.png", "assets/icon.png")
print(output.resolve())
