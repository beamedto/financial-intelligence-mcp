# Official MCP Registry Publishing Guide

Beamedto's hosted Streamable HTTP MCP server is published in the [Official MCP Registry](https://registry.modelcontextprotocol.io/) as [`com.beamedto/financial-intelligence`](https://registry.modelcontextprotocol.io/?q=com.beamedto%2Ffinancial-intelligence). Version `0.1.0` was first published on 30 December 2026 from this repository's [`server.json`](../server.json).

- **Registry listing:** <https://registry.modelcontextprotocol.io/?q=com.beamedto%2Ffinancial-intelligence>
- **Registry API record:** <https://registry.modelcontextprotocol.io/v0.1/servers/com.beamedto%2Ffinancial-intelligence/versions/latest>

No local stdio wrapper or separate npm/PyPI package is created or required; the official MCP Registry supports remote-only servers via the `remotes` array (`type: "streamable-http"`).

## Manifest details (`server.json`)

- **Schema:** `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`
- **Namespace / Name:** `com.beamedto/financial-intelligence`
- **Remote endpoints (`streamable-http`):**
  - `https://beamedto.com/mcp/account` — OAuth account endpoint (advertises OAuth Protected Resource Metadata via `WWW-Authenticate`; see [beamedto.com/developers#plans](https://beamedto.com/developers#plans) for allowances)
  - `https://beamedto.com/mcp?src=registry` — Public anonymous demo endpoint (no sign-in required). The `src=registry` tag lets us count calls that come through the listing. It changes nothing in the answers, and `https://beamedto.com/mcp` works the same. The account endpoint has no tag, because some OAuth clients compare that address exactly.
- **Version:** `0.1.1` (matches `serverInfo.version` returned by `initialize`)
- **Icon:** `https://beamedto.com/icon` (`image/png`, `64x64`)

## How ownership is verified

The `com.beamedto/*` namespace is tied to `beamedto.com` through the registry's [HTTP authentication](https://modelcontextprotocol.io/registry/authentication#http-authentication). The public half of an Ed25519 signing key is served at <https://beamedto.com/.well-known/mcp-registry-auth> in this form:

```text
v=MCPv1; k=ed25519; p=<base64-public-key>
```

The registry reads that file on every login, so it must stay live. It contains no secret. The private key is held by the Beamedto maintainers and is never stored in this repository.

## Publish a new version

A published version cannot be changed. Any change to `server.json` needs a new `"version"`. Whenever Beamedto bumps `MCP_SERVER_INFO.version` in production (for example to `0.2.0`), update `"version"` in `server.json` to match, then:

1. Install the official publisher CLI:

   ```bash
   brew install mcp-publisher
   ```

2. Validate the manifest from the repository root:

   ```bash
   mcp-publisher validate
   ```

3. Log in with the domain key. Read it from a file outside this repository so that it does not appear in shell history:

   ```bash
   mcp-publisher login http --domain beamedto.com --private-key-file /path/outside/this/repo/key.hex
   ```

4. Publish, then clear the saved login:

   ```bash
   mcp-publisher publish
   mcp-publisher logout
   ```

5. Confirm the record shows the new version with `"status": "active"` and `"isLatest": true`:

   ```bash
   curl -s "https://registry.modelcontextprotocol.io/v0.1/servers/com.beamedto%2Ffinancial-intelligence/versions/latest"
   ```

## Replace the signing key

If the private key is lost or exposed, create a new pair outside this repository. This needs OpenSSL 3, because the LibreSSL build included with macOS does not support Ed25519.

```bash
umask 077
openssl genpkey -algorithm Ed25519 -out key.pem

# Private key as hex, for --private-key-file
openssl pkey -in key.pem -outform DER | tail -c 32 | xxd -p -c 64 | tr -d '\n' > key.hex

# Public proof, to serve at /.well-known/mcp-registry-auth
echo "v=MCPv1; k=ed25519; p=$(openssl pkey -in key.pem -pubout -outform DER | tail -c 32 | base64)"
```

Deploy the new proof to `beamedto.com` before logging in again. The old key stops working for new logins as soon as the old proof is replaced.

Keep publishing under `com.beamedto/financial-intelligence`. Publishing the same server under `io.github.beamedto/*` would create a second, separate listing.
