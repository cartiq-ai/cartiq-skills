---
name: product-research
description: Research products to buy with the CartIQ API - search the resolved catalog with enforceable constraints, open a product, check its offers and price history, widen with alternatives and line candidates up with compare. Use when a user wants to find, shortlist, price-check or compare products in a market (for example "best wireless earbuds under $100 in the US").
---

# Product research with CartIQ

Read the `cartiq-api-basics` skill first if you have not: it explains minor-unit prices, typed absence and refusal codes, which this workflow relies on.

## Workflow

1. **Learn the market's grammar.** Call `describe()` once per market per session (free). Note the `hard_facets` (enforced filters), `soft_facets` (never filtered), the `filterable` and `sortable` columns, and any tool listed under `unavailable`.

2. **Split the request into hard constraints and preferences.**
   - Hard constraints a wrong answer would violate (a size, a colour, a connector, a budget, in stock) become `facets` (`key=value`, hard facets only), `filters` (`field OP value` over `filterable` columns), `max_price_minor` and `in_stock=true`.
   - Preferences ("good battery", "looks nice", a favoured brand the user would trade away) stay in `q` or in your own ranking. Never pass a soft facet as a filter: it is refused and echoed in `rejected_filters`.
   - Convert the budget into minor units of the market's currency (`$100` in `us` is `max_price_minor=10000`).

3. **Search.** `search(q="wireless earbuds noise cancelling", max_price_minor=10000, in_stock=true, limit=20)`. Before using the hits:
   - non-empty `rejected_filters`: a constraint was dropped. Correct it against `describe()` and search again, or tell the user.
   - `facet_coverage`: if a facet you care about is carried by a small fraction of the pool, say the market is mostly silent on it rather than concluding anything.
   - `exhaustive`: if you used `rerank_by` (for example `rerank_by="price_minor"`) and it is `false`, the order is over a relevance sample, so do not call the first hit "the cheapest".
   - hits without `price_minor` have no verified price. Say so; do not rank them as cheap.

   If the user names one specific product instead of a need, use the `catalog-resolution` skill (`resolve` or `lookup`) to get its SKU id rather than searching.

4. **Shortlist 3-6 candidates** that satisfy every hard constraint. For each:
   - `product(sku_id="...")` for the title, brand, facets, GTIN, merchant and page URL. A `null` field is "not published", not "none".
   - `offers(sku_id="...")` for item price, shipping, `delivered_minor`, stock and `verified_secs_ago`. One representative offer per SKU is published today; do not present it as every merchant.
   - Optionally `price_history(sku_id="...", days=90)` to say whether today's price is low for this product. Check `coverage.known_days` against `window_days` before calling anything a "90-day low"; missing days are unknown.

5. **Widen or narrow.**
   - `alternatives(sku_id="...", limit=10)` finds members of the same substitute cluster. If it returns a `reason`, the competitive set could not be determined: say that, do not invent substitutes.
   - `browse(tag="category:<slug>", in_stock=true)` lists established products carrying one tag (a category, `facet:<key>=<value>` or `brand:<name>`) when there is no query text.

6. **Compare.** `compare(sku_ids=["...", "..."])` aligns the shortlist on the controlled facet vocabulary. Lead with `differences` (the facets they genuinely disagree on) and each row's `role` (a hard-facet difference makes one option wrong for the user, a soft one merely a worse fit). Report `incomplete` facets as "not stated by all", not as differences, and name any `not_in_this_epoch` ids.

7. **Answer.** For each recommendation give: title and brand, price formatted in `price_currency` with how fresh it is, delivered cost if shipping is known, stock, the merchant page `url`, and why it fits the user's hard constraints. State caveats plainly: dropped filters, low facet coverage, unverified prices, partial price history.

## Costs

`search`, `product`, `offers`, `browse` cost 1 unit each, `price_history` 3, `compare` and `alternatives` 5. Narrow with search before calling the graph tools, and compare a shortlist, not every hit.

## Errors to expect

- `not_in_epoch` on `product` / `offers`: the SKU id is stale. Search or resolve again.
- `capability_unavailable` on `price_history` or `offers`: the market has not published that data. Do not retry; answer without it and say so.
- `unknown_parameter`, `invalid_argument`: fix the call; never retry unchanged.
