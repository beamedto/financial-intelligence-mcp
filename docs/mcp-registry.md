# Official MCP Registry Publishing Guide

This repository includes a validated [`server.json`](../server.json) manifest for registering Beamedto's hosted Streamable HTTP MCP server (`https://beamedto.com/mcp/account` with OAuth, and `https://beamedto.com/mcp` for anonymous demo access) in the [Official MCP Registry](https://registry.modelcontextprotocol.io/).

No local stdio wrapper or separate npm/PyPI package is created or required; the official MCP Registry supports remote-only servers via the `remotes` array (`type: "streamable-http"`).

## Manifest details (`server.json`)

- **Schema:** `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`
- **Namespace / Name:** `com.beamedto/financial-intelligence`
- **Remote endpoints (`streamable-http`):**
  - `https://beamedto.com/mcp/account` — OAuth account endpoint (advertises OAuth Protected Resource Metadata via `WWW-Authenticate`; see [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for allowances)
  - `https://beamedto.com/mcp` — Public anonymous demo endpoint (no sign-in required)
- **Version:** `0.1.0` (matches `serverInfo.version` returned by `initialize`)
- **Icon:** `https://beamedto.com/icon` (`image/png`, `64x64`)

## Option A: Publish under `com.beamedto/*` (recommended)

Using the `com.beamedto` namespace proves cryptographic ownership of `beamedto.com`, matching the hosted `https://beamedto.com/mcp/account` and `https://beamedto.com/mcp` endpoints.

1. Install the official publisher CLI (`mcp-publisher`):

   ```bash
   brew install mcp-publisher
   ```

   Or download the latest release binary from [modelcontextprotocol/registry](https://github.com/modelcontextprotocol/registry).

2. Generate an Ed25519 keypair for domain verification:

   ```bash
   openssl genpkey -algorithm ed25519 -out mcp-registry-key.pem
   ```

   Keep `mcp-registry-key.pem` outside this repository and never commit it.

3. Verify `beamedto.com` using either DNS or HTTP verification:
   - **DNS TXT verification:** Publish the public key TXT record requested by `mcp-publisher`, then run:

     ```bash
     mcp-publisher login dns --domain beamedto.com --private-key "<hex-private-key>"
     ```

   - **HTTP `.well-known` verification:** Serve the verification key at `https://beamedto.com/.well-known/mcp-registry-auth`, then run:

     ```bash
     mcp-publisher login http --domain beamedto.com --private-key "<hex-private-key>"
     ```

4. Publish the manifest from the repository root:

   ```bash
   mcp-publisher publish
   ```

5. Confirm the listing:

   ```bash
   curl -s "https://registry.modelcontextprotocol.io/v0/servers?search=beamedto"
   ```

## Option B: Publish under `io.github.beamedto/*` (GitHub OAuth only)

If you want to register immediately using GitHub organisation ownership without adding a DNS record or `.well-known` route:

1. Change `"name"` in [`server.json`](../server.json) to `"io.github.beamedto/financial-intelligence-mcp"`.
2. Authenticate as an owner of the `beamedto` GitHub organisation:

   ```bash
   mcp-publisher login github
   ```

3. Run `mcp-publisher publish` from the repository root.

## Updating the version

Whenever Beamedto bumps `MCP_SERVER_INFO.version` in production (for example `0.2.0`), update `"version"` in `server.json` to match and run `mcp-publisher publish` again.
