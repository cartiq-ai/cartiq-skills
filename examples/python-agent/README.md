# CartIQ example agent (Python, Claude Agent SDK)

A minimal research agent built with the [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk) (`claude-agent-sdk`). It connects to CartIQ over MCP and loads the skills in this repository as a local plugin, so the model learns how to call the 18 CartIQ tools and how to read their answers.

## Run it

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
cd examples/python-agent
uv sync

export ANTHROPIC_API_KEY=...        # or an existing Claude Code login
export CARTIQ_API_KEY=...           # your CartIQ key
export CARTIQ_MARKET=us             # market id: us, sg, jp, ...

uv run cartiq-agent "Find noise-cancelling earbuds under \$100 and compare the top three"
```

Tool calls are logged to stderr; the answer goes to stdout.

## Configuration

| variable | default | meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | | Claude credentials, read by the SDK as usual |
| `CARTIQ_AGENT_MODEL` | `claude-opus-5-5` | Claude model id |
| `CARTIQ_AGENT_MAX_TURNS` | `30` | turn cap for one question |
| `CARTIQ_API_KEY` | required | CartIQ API key, sent as a Bearer token |
| `CARTIQ_MARKET` | `us` | market id |
| `CARTIQ_MCP_TRANSPORT` | `http` | `http`: hosted MCP at `https://serve.cartiq.net/markets/{market}/mcp`. `stdio`: run the local `cartiq-mcp` binary from [cartiq-ai/cartiq-mcp](https://github.com/cartiq-ai/cartiq-mcp) |
| `CARTIQ_MCP_COMMAND` | `cartiq-mcp` | path to the stdio binary |
| `CARTIQ_SERVE_URL` | `https://serve.cartiq.net` | API base for the hosted transport (must be https) |

## How it is wired

`cartiq_example_agent/config.py` builds the `ClaudeAgentOptions`:

- `mcp_servers={"cartiq": {"type": "http", "url": ..., "headers": {"Authorization": "Bearer ..."}}}` (or a stdio server);
- `plugins=[{"type": "local", "path": <repo root>}]` and `skills=["cartiq:cartiq-api-basics", ...]`, so exactly this repository's skills are enabled;
- `setting_sources=[]`, so your own Claude Code settings and skills are not mixed in;
- built-in tools limited to `Skill` and `Read`, with the CartIQ MCP tools pre-approved.

## Tests

```sh
uv run pytest
```

The tests need no network or keys. They lint every `SKILL.md` (frontmatter, tool names and parameters checked against the tool list vendored from the API spec in `tests/fixtures/cartiq_api.json`, links, refusal codes) and check the option builder.
