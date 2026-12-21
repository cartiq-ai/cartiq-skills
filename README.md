# CartIQ Agent Skills

[![CI](https://github.com/cartiq-ai/cartiq-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/cartiq-ai/cartiq-skills/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/cartiq-ai/cartiq-skills)](LICENSE)

[Agent Skills](https://agentskills.io) that teach AI agents to use the [CartIQ](https://www.cartiq.net) commerce API correctly, plus a minimal example agent built with the Claude Agent SDK.

CartIQ answers questions about a market's resolved product catalog through 18 tools: search, product details, offers and price history, alternatives and comparison, catalog resolution by title or barcode, and market intelligence (market maps, gaps, white space, trends, brand briefs, assortment gaps). Its answers are deliberately explicit about what they do not know. These skills make sure an agent reads that correctly instead of turning "no verified price" into "free" or "too little data" into "no opportunity".

## Skills

| skill | use it for | tools |
|---|---|---|
| [`cartiq-api-basics`](skills/cartiq-api-basics/SKILL.md) | shared rules: typed absence, `facet_coverage`, `rejected_filters`, minor-unit prices, confidence priors, evidence classes, refusal codes and `x-retry` | all |
| [`product-research`](skills/product-research/SKILL.md) | find, shortlist, price-check and compare products | `describe`, `search`, `product`, `offers`, `price_history`, `alternatives`, `browse`, `compare` |
| [`market-gaps`](skills/market-gaps/SKILL.md) | category landscapes, gaps, white space, trends; brand line extensions; retailer assortment gaps | `market_map`, `gaps`, `whitespace`, `trend`, `brand_brief`, `assortment_gap`, `position` |
| [`catalog-resolution`](skills/catalog-resolution/SKILL.md) | which product is this title or barcode; why did a merchant's listing not resolve | `resolve`, `lookup`, `product`, `compare`, `why_not` |

## Connect an agent to CartIQ

You need a CartIQ API key and a market id (for example `us`, `sg`, `jp`).

| surface | endpoint |
|---|---|
| HTTP | `GET https://serve.cartiq.net/markets/{market}/v1/<tool>` with `Authorization: Bearer <key>` |
| Hosted MCP (Streamable HTTP) | `https://serve.cartiq.net/markets/{market}/mcp` with `Authorization: Bearer <key>` |
| Local MCP (stdio) | `cartiq-mcp` from [cartiq-ai/cartiq-mcp](https://github.com/cartiq-ai/cartiq-mcp), with `CARTIQ_API_KEY` and `CARTIQ_MARKET` set |

A market that is still loading answers `503 jurisdiction_not_ready`; the skills teach agents to back off and retry rather than report an empty market.

## Use with Claude Code

**As a plugin** (recommended; keeps the skills updatable):

```text
/plugin marketplace add cartiq-ai/cartiq-skills
/plugin install cartiq@cartiq-ai
```

**Or copy the skills** into your user or project skills directory:

```sh
git clone https://github.com/cartiq-ai/cartiq-skills
cp -r cartiq-skills/skills/* ~/.claude/skills/        # every project
# or
cp -r cartiq-skills/skills/* .claude/skills/          # this project only
```

Then register the CartIQ MCP server under the name `cartiq`:

```sh
# hosted
claude mcp add --transport http cartiq https://serve.cartiq.net/markets/us/mcp \
  --header "Authorization: Bearer $CARTIQ_API_KEY"

# or local stdio binary
claude mcp add cartiq --env CARTIQ_API_KEY="$CARTIQ_API_KEY" --env CARTIQ_MARKET=us -- cartiq-mcp
```

Ask something like "What are the gaps in the US robot vacuum market?" and Claude loads the matching skill.

## Use with other clients

Each directory under `skills/` is a self-contained skill in the open Agent Skills format (`SKILL.md` with `name` and `description` frontmatter, plus optional reference files). Any Agent Skills-compatible client can load them from that directory; consult your client's documentation for where it looks. Clients without skills support can still use the Markdown as system-prompt material alongside an MCP connection.

## Example agent

[`examples/python-agent`](examples/python-agent) is a small Claude Agent SDK agent that connects to the hosted MCP endpoint (or the stdio binary), loads this repository as a plugin and answers one question:

```sh
cd examples/python-agent
uv sync
export ANTHROPIC_API_KEY=... CARTIQ_API_KEY=... CARTIQ_MARKET=us
uv run cartiq-agent "Compare the three cheapest in-stock 65-inch OLED TVs"
```

The default model is `claude-opus-5-5`; set `CARTIQ_AGENT_MODEL` to change it.

## Tests

`uv run pytest` in `examples/python-agent` lints every skill: valid frontmatter, every tool and parameter a skill names exists in the API's published tool list (vendored from the API spec), links resolve, and the refusal-code reference matches the API. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Security reports: see [SECURITY.md](SECURITY.md).
