# CartIQ refusal codes

Every refusal is a JSON body `{"code", "error"}` sent with the status below. Branch on `code`. `x-retry` says what to do next (see the main skill for the policies). Refusals are never billed.

| code | status | x-retry | when |
|---|---|---|---|
| `invalid_argument` | 400 | `never` | An argument has the wrong type, is out of range, or breaks the tool's own rule, such as compare with fewer than two ids. |
| `invalid_gtin` | 400 | `never` | The barcode given to lookup cannot be a GTIN: wrong length, a check digit that does not verify (usually a misread), a placeholder, or a store-internal code. Checked before billing; scan again. |
| `unknown_parameter` | 400 | `never` | The request named a parameter the tool does not accept; the message lists the ones it does. |
| `repeated_parameter` | 400 | `never` | A single-valued parameter was sent more than once. List parameters may repeat or use commas; single values may not. |
| `region_mismatch` | 400 | `never` | The region argument names a different market from the one in the path. |
| `unknown_category` | 400 | `never` | The category argument is not a leaf slug in this market's taxonomy. |
| `unknown_tool` | 404 | `never` | The path names a tool this market does not publish; the message lists the ones it does. |
| `not_in_epoch` | 404 | `never` | The SKU is not in the epoch this market is currently serving. A listing this market has never seen is not an error: why_not answers it with the verdict `Unknown`. |
| `capability_unavailable` | 503 | `after_publication` | The market is serving, but not this tool: either its measured evidence does not yet support the capability the tool needs, or the data the tool reads has not been published for the current epoch. Not billed. |
| `jurisdiction_not_configured` | 404 | `never` | The market id in the path is not one this service serves. |
| `jurisdiction_not_ready` | 503 | `backoff` | The market is configured but its catalog is still loading or has not passed readiness. |
| `draining` | 503 | `backoff` | The replica that answered is shutting down; a retry reaches another one. |
| `select_jurisdiction` | 400 | `never` | An unscoped path was used where more than one market is served; put the market in the path. |
| `missing_key` | 401 | `never` | No API key was sent in the Authorization or x-api-key header. |
| `invalid_key` | 401 | `never` | The key is not recognised, has been revoked, or belongs to a suspended account. A newly created key is also refused until it goes live. |
| `rate_limited` | 429 | `after_header` | The account's per-minute rate on the replica that answered is spent; wait for the retry-after header. |
| `quota_exhausted` | 429 | `never` | The plan's monthly quota is used up and the plan has a hard cap; retrying does not help until the month rolls over or the plan changes. |
| `quota_unavailable` | 503 | `after_header` | The plan has a hard cap and this replica cannot yet verify the month's usage against it, so it refuses rather than serve uncapped. Transient: wait for the retry-after header. Not billed. |
| `out_of_scope` | 403 | `never` | The call names a merchant this account has not verified, or the account's kind cannot read merchant-scoped data. |
| `app_budget_exhausted` | 429 | `after_header` | An app token's call, refused because the consumer app's daily budget across the whole fleet is spent. The retry-after header is the time to the next UTC day. |
| `origin_not_allowed` | 403 | `never` | A browser page on an origin that may not call this API sent the request. MCP clients outside a browser send no Origin and are not affected. |
| `timeout` | 504 | `backoff` | The replica did not finish this request inside its deadline and refused it rather than queueing it further. Retry with backoff. |
| `unavailable` | 503 | `backoff` | Storage or the search engine failed while answering on the replica that answered. Ours, not the request's: retry with backoff. Not billed. |
| `internal` | 500 | `backoff` | The query failed inside the service; it may be retried. Not billed. |
