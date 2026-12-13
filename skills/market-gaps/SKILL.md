---
name: market-gaps
description: Analyse the supply and demand of a market with the CartIQ API - map how crowded each category is and at what prices (market_map), rank gaps (gaps), find demand nobody serves (whitespace), see what is emerging or dying (trend), and suggest line extensions for a brand (brand_brief) or missing assortment for a retailer (assortment_gap). Use for category landscapes, opportunity sizing, product planning, and competitive assortment questions from brands, retailers and analysts.
---

# Market gaps and opportunities with CartIQ

Read the `cartiq-api-basics` skill first. These tools make claims about a market's structure, so the evidence and coverage fields matter more here than anywhere else.

## Before you start

- Call `describe()`. If the tools you need are listed under `unavailable`, the market's measured evidence does not support them yet; say so instead of calling them and receiving `capability_unavailable`.
- Categories are leaf slugs. Get them from `market_map()` (no `category`: every category in the market) or from the `category` field of search hits. A guessed slug is refused with `unknown_category`.

## Tools and what they answer

| question | call |
|---|---|
| How crowded is this category, at what prices, how concentrated? | `market_map(category="<slug>")` |
| Where are the holes: thin space, price gaps, over-served cells? | `gaps(category="<slug>", limit=25)` |
| What do people ask for that nobody sells? | `whitespace(category="<slug>")` |
| What is emerging or dying since the last epoch? | `trend(category="<slug>")` |
| What could this brand make next? | `brand_brief(brand="<brand as the catalog names it>")` |
| What do overlapping competitors carry that this merchant does not? | `assortment_gap(merchant="example.com", min_core=2)` |
| Where does one product sit in its market? | `position(sku_id="...")` |

## Workflow

1. **Map supply.** `market_map(category=...)` returns cells (category x facet combination) with `skus`, `brands`, `merchants`, `price_p10`/`price_p50`/`price_p90`, `brand_concentration` and `in_stock_ratio`. Read `coverage` and `absence_is_evidence` first: if `absence_is_evidence` is `false`, empty or thin cells cannot be read as absent from the market.

2. **Rank the gaps.** `gaps(category=...)` returns findings of kind `ThinSpace`, `PriceGap`, `RegionalGap`, `OverServed`, `WhiteSpace` (and `trend` adds `Emerging`, `Dying`). Each has an `evidence_class`, the counts behind it (`citation`), the `facets` and `price_band` it is about, `negative` (a warning rather than an opening), and `falsified_by`. Ranking is class-first, so keep the order: a `structural` hole never outranks a `measured` one however large it looks. An empty `findings` list with low `coverage` means "too thin to say", not "saturated".

3. **Check demand.** `whitespace(category=...)` is the only finding supply data cannot produce, because it needs observed queries. If the answer has `blind` instead of findings, report which blindness (no demand observed, demand below the anonymity floor, or coverage too thin). Never turn `blind` into "there is no white space".

4. **Check movement.** `trend(category=...)` compares the two most recent epochs. `insufficient_history` means there was nothing to compare; an empty `findings` list with `compared_cells > 0` means nothing moved. Only `emerging_readable` cells could show `Emerging` at all, since it needs measured demand.

5. **For a brand:** `brand_brief(brand=...)` lists, per category, facet values that every peer brand covering the same ground carries and this brand does not, with the `peers`. Each brief is `structural` unless demand for it was `measured`. If `briefs` is empty, read `reason`.

6. **For a retailer:** `assortment_gap(merchant=..., min_core=...)` lists SKUs that merchants with genuinely deep overlapping catalogs carry and this merchant does not, demand-weighted, with `core_merchants`. Raise `min_core` to require more competitors to agree. It needs a merchant verified on the key's account, otherwise `out_of_scope`. Follow up interesting SKUs with `product(sku_id=...)`.

## Reporting

- Lead with `measured` findings, then `revealed`, then `structural`, and label each. Call `structural` findings hypotheses.
- Quote the counts (`citation`: SKUs, brands, merchants, queries) and the market `coverage`, so a reader can judge the denominator.
- State each finding's `falsified_by` as "what would prove this wrong".
- `price_band` is in whole units of the reference currency; market-map percentiles follow `reference_currency` too. Name the currency.
- Say when a list was `truncated`.
- Do not present a gap as a sales forecast. These are structural readings of a published catalog.

## Costs

Every tool here is a graph traversal (5 units). Map first, then drill into the two or three categories that matter instead of calling every tool for every category.
