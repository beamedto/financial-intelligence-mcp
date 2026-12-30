# Connecting Beamedto to Claude Desktop

## Option A: Custom Connector with OAuth (recommended)

Claude Desktop and `claude.ai` support remote Streamable HTTP MCP servers with OAuth natively through Custom Connectors:

1. Open **Claude Desktop** (or visit [claude.ai](https://claude.ai)).
2. Open **Settings > Connectors** (in some builds: **Customize > Connectors**).
3. Click **Add Custom Connector**.
4. Enter:
   - **Name:** `beamedto`
   - **Remote MCP server URL:** `https://beamedto.com/mcp/account`
5. Save the connector, then follow the OAuth prompt to sign in with your free [Beamedto account](https://beamedto.com/account) and approve `profile` access. See [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for current allowances.
6. Start a new conversation and ask Claude to run `get_daily_briefing` or look up `NVDA` via Beamedto.

To test without creating an account, use `https://beamedto.com/mcp` instead and skip OAuth.

## Option B: Local stdio bridge via `mcp-remote` (fallback for older builds)

If your Claude Desktop plan or build only supports local `claude_desktop_config.json` stdio servers, you can bridge to the public anonymous demo (`https://beamedto.com/mcp`) with [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) (requires Node.js 18+):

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

> **Note on OAuth with `mcp-remote`:** `https://beamedto.com/mcp/account` uses OAuth Client ID Metadata Documents rather than Dynamic Client Registration. Using `mcp-remote` against `/mcp/account` requires passing `--client-metadata-url` with a hosted client metadata document; for OAuth sign-in without extra setup, use Option A (Custom Connector).

Restart Claude Desktop after saving the file.
