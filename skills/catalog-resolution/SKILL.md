---
name: catalog-resolution
description: Identify exactly which canonical product a messy merchant title, a pasted product name or a scanned barcode refers to with CartIQ resolve and lookup, and diagnose why a merchant's own listing did or did not resolve with why_not. Use for matching listings to SKUs, barcode scans, de-duplicating products across stores, and merchant feed troubleshooting.
---

# Catalog resolution with CartIQ

Read the `cartiq-api-basics` skill first. Resolution is where guessing does the most damage: a variant sibling (another size, colour or pack) and the same product reworded look identical in text. Let the API's decision drive what you do.

## From a title or name: resolve

`resolve(q="Acme X200 Wireless Earbuds - Black, 2nd gen")` returns either a resolved answer (`resolved: true`, `sku_id`, `title`, `brand`, `facets`, `margin_over_runner_up`, `caveat`, `decision`) or `resolved: false` with a `reason`.

Branch on `decision.action`:

- `act` - the top hit cleared the margin and confidence tests. Use `sku_id`. Mention `caveat` if it says anything material.
- `ask` - get one of the fields in `decision.ask_for` before acting:
  - `gtin`: ask for the barcode, then call `lookup` (strongest signal).
  - `brand`: ask which brand; the title is ambiguous across makers.
  - `hard_facet`: ask the colour, size or pack that distinguishes variants, and put it in `q`.
  - `mpn`: ask for the manufacturer part number and include it in `q`.
  - `title_detail`: ask for more of the title or description.
- `refuse` - the candidates are within noise, or nothing matched. Present what you know and do not pick one.

`resolved: false` means the product is not in this market's catalog, not that it does not exist. `confidence` is a prior (`confidence_basis: "prior"`), not a measured accuracy; do not quote it as a probability. A small `margin_over_runner_up` means the answer was close to a neighbour.

## From a barcode: lookup

`lookup(gtin="0012345678905")` accepts EAN-13, UPC-A, UPC-E, GTIN-14 or ISBN-10 as typed or scanned. It folds the code to GTIN-14 (returned as `gtin`) and verifies the check digit before searching.

- refused with `invalid_gtin` (400): the code cannot be a GTIN (wrong length, bad check digit, placeholder or store-internal code). Usually a misread: ask the user to scan or type it again. Do not retry the same string.
- `resolved: true`: same shape as `resolve`, with `decision.action` normally `act`.
- `resolved: false`, `refusal: "not_in_catalog"`: a valid code this catalog does not carry. Coverage, not existence. Offer to `resolve` the product name instead.
- `resolved: false`, `refusal: "ambiguous"`: several SKUs share the code, listed in `candidates`. That is a catalog defect: present the candidates (use `compare(sku_ids=[...])` to show how they differ) and let the user choose.

After either tool, `product(sku_id="...")` confirms the title, brand, facets, GTIN and merchant page before you act on the match.

## Merchant appeal path: why_not

`why_not(merchant="example.com", url="https://example.com/products/x200-black")` explains what happened to one listing. `merchant` is the merchant's domain exactly as verified on the key's account; `url` is the product page as the storefront publishes it (for a product with variants, the variant's URL). A merchant not verified on the account is refused `out_of_scope`.

The `verdict` is one of:

- `Resolved` - attached to `sku` by `method` (`Gtin`, `Mpn`, `ImageHash`, `Semantic`) with `confidence_milli` (thousandths) at `epoch`.
- `Ambiguous` - a plausible merge was blocked by `blocker`, with `candidates` and a `fix_hint`:
  - `ConflictingIdentifier`: two trusted identifiers disagree; correct the GTIN or MPN in the feed.
  - `HardFacetConflict`: a variant attribute (size, colour, pack) disagrees; publish it per variant.
  - `BrandConflict`: brands disagree; publish the manufacturer's brand string.
  - `BelowThreshold`: genuinely undecided; add a GTIN or MPN.
  - `SizeTripwire`: the cluster was rebuilt more strictly; distinguish the variants explicitly.
- `Rejected` - declined with `reason` and `fix_hint`: `MissingIdentifierAndWeakTitle`, `TitleBelowMinSignal`, `CategoryUnassignable`, `ProhibitedCategory`, `StaleFeed`.
- `Unknown` - this listing was never seen, usually because the feed did not submit it. That is itself the answer.

Relay the `fix_hint` as a concrete change the merchant can make and verify in the next publication. Improving a feed improves accuracy, not placement: CartIQ does not sell position.

## Costs

`resolve`, `lookup` and `product` cost 1 unit; `why_not` and `compare` cost 5.
