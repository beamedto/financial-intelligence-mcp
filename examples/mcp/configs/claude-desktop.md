# Connecting Beamedto to Claude Desktop

## Option A: Custom Connector (recommended)

Claude Desktop and `claude.ai` support remote Streamable HTTP MCP servers natively through Custom Connectors:

1. Open **Claude Desktop** (or visit [claude.ai](https://claude.ai)).
2. Open **Settings > Connectors** (in some builds: **Customize > Connectors**).
3. Click **Add Custom Connector**.
4. Enter:
   - **Name:** `beamedto`
   - **Remote MCP server URL:** `https://beamedto.com/mcp`
5. Save the connector. No OAuth configuration or API key is required during the free public beta.
6. Start a new conversation and ask Claude to run `get_daily_briefing` or look up `NVDA` via Beamedto.

## Option B: Local stdio bridge via `mcp-remote` (fallback for older builds)

If your Claude Desktop plan or build only supports local `claude_desktop_config.json` stdio servers, you can bridge to `https://beamedto.com/mcp` with [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) (requires Node.js 18+):

Edit your Claude Desktop config file:
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "beamedto": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://beamedto.com/mcp"]
    }
  }
}
```

Restart Claude Desktop after saving the file.
