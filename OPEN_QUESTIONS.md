# Open questions

Things MyFundedPerps' public documentation did not say when it was read on
2026-12-30. They are questions, not answers. Nothing here is a rule, and nothing
here is a complaint: each is a gap a reader has to fill by asking MFP.

When the skill is asked one of these, the honest answer is "not in MFP's docs",
followed by what the docs do say (quoted below with its source in `ref/`).

After a refresh, check each question against the new pages before repeating it.
MFP may have answered it.

## 1. When does a closed market reopen?

What the docs say: a quote for a closed market answers `503 quote_unavailable`
with `X-Quote-Unavailable-Reason: market_closed`, and "The timer does not predict
when the market will reopen." [api-troubleshooting.md "Why is a quote unavailable?"]
Session hours are a table for people, in New York time, with holiday exceptions
[guides__trading-guide.md "Trading hours"].

What they do not say: the `Market` schema in openapi.yaml has `trading_enabled`
and `reduce_only` and no field for the next session, and no endpoint returns one.

Question: is there, or will there be, a machine-readable way to learn when a
closed market's next session starts?

## 2. Do GETs refused together each lengthen the hourly cooldown, and how many step it?

What the docs say: "Repeated requests while the hour is full escalate the minimum
cooldown from **1 minute** to **5 minutes**, then **15 minutes**."
[errors-and-rate-limits.md "Per-key and sustained GET limits"]

What they do not say: how many repeated requests move the cooldown one step, and
whether several GETs sent at the same moment (one screen's worth of reads, all
refused together) count as one repeat or as several.

Question: what exactly counts as one repeated request, and how many of them
step the cooldown?

## 3. Does a refused GET count toward the minute or the hourly window?

What the docs say: the only sentence about a refused request counting is in the
Trader Lockout section and is about starting a lockout: "Retrying sooner returns
`429` and counts as a refused request." [errors-and-rate-limits.md "Trader Lockout"]

What they do not say: whether a GET answered `429` is itself counted in the
60 / 30 a minute or the 600 / 300 an hour.

Question: does a GET that is refused with `429` use up any of either window?

## 4. Are the remaining-read headers sent on every successful GET, and why are they not in the contract?

What the docs say: "Successful default GETs can include
`X-RateLimit-Remaining-Minute` and `X-RateLimit-Remaining-Hour`." and "They may be
absent on initial requests, after an idle period, on exempt routes or when no
fresh count is available." [errors-and-rate-limits.md "Estimate remaining reads"]

What they do not say: whether a client can expect them on most counted GETs or
only sometimes; whether they are also sent on a `429`. The four header names
(`X-RateLimit-Remaining-Minute`, `-Remaining-Hour`, `-Reset-Minute`,
`-Reset-Hour`) appear in that one section and nowhere in openapi.yaml.

Question: when are these headers sent, and will they be added to openapi.yaml?

## 5. Is there a maximum for an hourly Retry-After?

What the docs say: for the minute limit, `Retry-After` is "whole seconds up to
`60`". For the hourly limit the docs give a "minimum cooldown" of 1, 5, then 15
minutes. [errors-and-rate-limits.md "Per-key and sustained GET limits"]

What they do not say: an upper bound for the hourly `Retry-After`.

Question: can an hourly `Retry-After` exceed 15 minutes, and is there a ceiling?

## 6. Does GET /v1/key count toward the GET budgets?

What the docs say: the limits apply "on `GET /v1/*` requests", and the routes
named as using only the per-IP budget are `GET /v1`, `GET /v1/restricted-countries`
and `GET /v1/markets`. [errors-and-rate-limits.md "Per-key and sustained GET limits"]

What they do not say: `GET /v1/key` is not mentioned either way. By the wording
it is a counted read; that is a reading, not a statement.

Question: is `GET /v1/key` counted?

## 7. Which headers does each GET 429 carry?

What the docs say: the header table lists `X-RateLimit-Window`,
`X-RateLimit-Remaining` and `X-RateLimit-Reset` for a budget `429`
[errors-and-rate-limits.md "Rate-limit headers"], and openapi.yaml's `RateLimited`
response lists them too. The two bullets that describe the minute and the hourly
`429` name only `Retry-After`, `X-RateLimit-Scope`, `X-RateLimit-Limit` and `Link`
[errors-and-rate-limits.md "Per-key and sustained GET limits"].

Question: are the window, remaining and reset headers on both the minute and the
hourly `429`? (Until that is confirmed, a client can fall back on
`X-RateLimit-Limit` to tell the two apart: `60` or `30` against `600` or `300`.)

## 8. What is the error code of a 503 for an unavailable quote, in the contract?

What the docs say: "A `503 quote_unavailable` can include
`X-Quote-Unavailable-Reason`." [api-troubleshooting.md "Why is a quote unavailable?"]
openapi.yaml describes the `503` on `/v1/markets/{market_id}/quote` and its reason
header.

What they do not say: the string `quote_unavailable` does not appear in
openapi.yaml, and the server-error section names only `503 service_busy` and
`503 service_unavailable` [errors-and-rate-limits.md "Server errors"]. The
`error.code` of the `503` sent "If the rate limiter is unavailable" is not given.

Question: is `quote_unavailable` the `error.code` of that response, and what code
does the rate-limiter `503` carry?

## 9. Do reads made through an MCP session count toward the GET budgets?

What the docs say: on the MCP server "every tool call runs as an authenticated REST
request under your session" [mcp-server.md "What is the MCP server?"], and "The MCP
host applies the same limits as the REST hosts: about 300 requests per minute per IP
address" [mcp-server.md "Rate limits"]. The minute and hourly GET limits are given
per key type, for `fp_live_` and `fp_test_` keys
[errors-and-rate-limits.md "Per-key and sustained GET limits"].

What they do not say: whether a read tool called under a live OAuth session (which
uses no API key) is counted in the same minute and hourly GET budgets as the user's
API keys. The rate-limit page does not mention MCP or OAuth sessions in that section.

Question: does a read made through an MCP session spend the same 60 a minute and 600
an hour that the user's live keys share?
