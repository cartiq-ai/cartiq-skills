---
name: cartiq-api-basics
description: Shared rules for calling the CartIQ commerce API (18 tools over HTTP or MCP) - how to read typed absence, facet_coverage, rejected_filters, exhaustive, minor-unit prices, confidence priors and evidence classes, and how to act on refusal codes and their x-retry policy. Use whenever a CartIQ tool returns an error, an empty list, a null, a price or a confidence, and before reporting any CartIQ result as fact.
---

# CartIQ API basics

CartIQ answers questions about one market (a country catalog) at a time. Every answer is grounded in a published *epoch* of a resolved catalog, and every response says what it does not know. Most mistakes an agent makes with this API come from reading an absence as a fact. Read this before reporting results.

## Reaching the tools

| surface | how |
|---|---|
| HTTP | `GET https://serve.cartiq.net/markets/{market}/v1/<tool>?param=value` with `Authorization: Bearer <key>` (or `x-api-key: <key>`) |
| Hosted MCP | `https://serve.cartiq.net/markets/{market}/mcp` (Streamable HTTP, stateless), `Authorization: Bearer <key>` |
| Local MCP (stdio) | the `cartiq-mcp` binary from github.com/cartiq-ai/cartiq-mcp, configured with `CARTIQ_API_KEY` and `CARTIQ_MARKET` |

`{market}` is a lowercase market id such as `us`, `sg` or `jp`. In Claude Code the MCP tools appear as `mcp__cartiq__<tool>` when the server is registered under the name `cartiq`. List parameters (`facets`, `filters`, `sku_ids`) may be repeated or comma-separated over HTTP and are JSON arrays over MCP.

The tools: `search`, `describe`, `browse`, `product`, `resolve`, `lookup`, `offers`, `price_history`, `compare`, `alternatives`, `position`, `market_map`, `gaps`, `trend`, `whitespace`, `brand_brief`, `assortment_gap`, `why_not`. Call `describe()` first in a new market: it is free, it lists which facets are hard (enforced) and soft (never filtered), which columns `filters` and `rerank_by` accept, and which tools this market currently refuses (`unavailable`), so you learn that once instead of from a 503 per tool.

## Prices are integers in minor units

- Every `*_minor` field (`price_minor`, `max_price_minor`, `delivered_minor`, `shipping_minor`, `price_floor_90d_minor`, `lowest_minor`, `highest_minor`) is an integer in the minor unit of the response's `price_currency`.
- Convert with the currency's ISO 4217 exponent, not a fixed 100: USD/EUR/GBP/SGD have 2 decimals (`129900` = 1,299.00), JPY/KRW/VND have 0 (`129900` = 129,900), BHD/KWD/OMR have 3.
- Budgets go the other way: "under $50" in a USD market is `max_price_minor=5000`.
- Gap and trend findings carry `price_band` as `low-high` in **whole units** of the reference currency, not minor units.
- `currency` may name only the market's reference currency (the default) or its native one; anything else is refused. When converted, `price_conversion` gives the rate and `fx_as_of`; mention it.
- Freshness is a number: `price_age_secs` (search/browse hits) and `verified_secs_ago` (offers). Prices are read from the published baseline, never fetched live. Say how old a price is when it matters, and use `max_price_age_secs` to refuse stale ones.

## Absence is typed

An empty list, a missing or `null` field, and a named refusal mean different things. Never collapse them into "none".

| you see | it means | say |
|---|---|---|
| hit or offer without `price_minor` | no verified price | "price not verified", never free or zero; such items are excluded from price filters |
| `null` / omitted field on `product` | this epoch did not publish it | "not published", not "has none" |
| `resolve` with `resolved: false`, `lookup` refusal `not_in_catalog` | not in **our** catalog | a statement about coverage, not that the product does not exist |
| `trend` with `insufficient_history` (and `findings: null`) | only one epoch to compare | not the same as an empty `findings` list, which means nothing moved |
| `whitespace` with `blind` (and `findings: null`) | it cannot see (no demand observed, demand below the anonymity floor, or coverage too thin) | quote which blindness; never "no white space" |
| `absence_is_evidence: false` on `market_map` / `gaps` | taxonomy `coverage` is below the floor | an empty cell is not proof of absence |
| `alternatives` with `reason`, `position` without `substitutes`, `brand_brief` with `reason` | the competitive set could not be determined | not "no competitors" |
| `price_history` days missing; `coverage.known_days < window_days` | no reading those days | absent days are unknown, not zero or unchanged |
| `compare` row in `incomplete` | some products declared the facet, some did not | not a difference |
| `compare` `undeclared` | nobody declared it | "none of these say" |
| `compare` `not_in_this_epoch` | ids the epoch does not hold | named, not silently dropped |
| `truncated: true`, `offers_not_read > 0` | a cap was hit | "at least", not "all" |

`offers` currently publishes one representative offer per SKU per epoch, and its `note` says so. Do not present it as every merchant's price.

## Search trust fields

Check these on every `search` response before you summarise it:

- `rejected_filters` - any facet, filter or ordering the server could not apply, echoed back. If non-empty, your constraint was **not** applied and the results are broader than asked. Fix the argument (see `describe()`) and search again, or tell the user the constraint was dropped. Never present such results as filtered.
- `facet_coverage` - `[facet, fraction]` pairs: what fraction of the candidate pool carried each facet. A facet at 0.3 means 70% of the pool is silent on it; say so before claiming a market "mostly" has some property.
- `exhaustive` - when you used `rerank_by`, the ordering is a true sort only if this is `true`. If `false`, "cheapest" means "cheapest of a relevance sample"; say so or narrow the query.
- `total` - a lower bound when semantic retrieval is on. Report "at least N".
- Soft facets are never applied as filters. Put preferences in `q` or rank the hits yourself.

## Decisions, confidence and evidence

- `resolve` and `lookup` return `decision.action`: `act` (safe to use the top answer), `ask` (request one of the fields in `ask_for` first), `refuse` (candidates are within noise or nothing matched: present options, do not pick). Branch on `action`.
- `confidence` is a **prior** (`confidence_basis: "prior"`), from a hand-written table, not a measured precision. Do not quote it as a probability of being right.
- Findings carry an `evidence_class`, weakest first: `structural` (a hole in the topology: a hypothesis), `revealed` (supply-side behaviour only), `measured` (observed demand above the anonymity floor). Report the class with every finding, and the `falsified_by` observation that would overturn it.

## Refusals

Every refusal is `{"code", "error"}`. Act on `code`; `error` is prose whose wording may change. Over MCP, a refused tool call is a result with `isError: true` whose text is that same JSON body. Refusals are never billed.

Each code has an `x-retry` policy:

| x-retry | do |
|---|---|
| `never` | do not retry the same call. Fix the argument, ask the user, or report it. |
| `after_header` | wait for the `retry-after` header, then retry once. |
| `backoff` | retry with exponential backoff (for example 1s, 2s, 4s; stop after 3 attempts). |
| `after_publication` | the tool cannot answer until the market publishes new data. Do not retry in this session; use another tool or report it. |

The codes you will meet most: `invalid_argument` (out of bounds or wrong type), `unknown_parameter`, `unknown_category` (use a leaf slug from `market_map()` or a search hit's `category`), `not_in_epoch` (the SKU id is not in the serving epoch: re-resolve it), `invalid_gtin`, `capability_unavailable`, `jurisdiction_not_ready` (the market is still loading: back off), `rate_limited`, `quota_exhausted` (do not retry), `out_of_scope` (merchant tools need a merchant verified on the key's account). The full table is in [errors.md](errors.md).

Every response carries `x-request-id`; quote it when reporting a problem.

## Cost

Each call is metered: `catalog_read` = 1 unit (`search`, `resolve`, `lookup`, `browse`, `product`, `offers`), `history_read` = 3 (`price_history`), `graph_traversal` = 5 (`compare`, `alternatives`, `position`, `market_map`, `gaps`, `trend`, `whitespace`, `brand_brief`, `assortment_gap`, `why_not`). `describe` is free. Use the cheap tools to narrow before calling graph tools, and do not fan graph tools out over long lists without a reason.
