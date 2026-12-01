# Changelog

This is the Python release history. TypeScript package naming is independent:
`@mangrove-ai/sdk` 1.x is MangroveAI; historical `@mangrove-ai/sdk` 0.x references describe Markets,
which moves to `@mangrove-ai/markets`. See the [migration notice](docs/typescript-package-migration.md).

All notable changes to the MangroveAI Python SDK will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.8.1] - Unreleased candidate

### Fixed

- Return `CALLER_LIMIT_REACHED` HTTP 429 errors immediately instead of automatically
  sleeping and retrying an exhausted provider allowance. Preserve `retry_after`
  for caller scheduling; transient rate-limit retries remain unchanged.

## [2.8.0] - 2026-11-25

- Add `market_data.get_orderbook`, `get_orderbook_history`, `get_order_flow`,
  and `get_liquidation_levels`, with matching TypeScript REST declarations.
  CoinAPI supplies bounded spot books and trades; Nansen supplies one page of
  reported Hyperliquid position liquidation prices. Source timestamps, nulls,
  quality, and coverage are preserved. Requires the matching API and Roots
  implementation; no collection job, automatic pagination, or provider fallback
  is added. See the [coverage guide](docs/bitcoin-market-data.md).

### Earlier changes

- Add Oracle result-search controls to `oracle.list_results` and
  `oracle.list_results_iter`: recorded-day bounds (`min_days`, `max_days`),
  `use_irr_duration_default`, simple annualized return bounds, mean
  closed-trade return bounds, daily-return bounds and `min_closed_trades`.
  The SDK forwards them unchanged, including zero and false. Oracle applies its
  182-day minimum only when `min_irr` is set and `min_days` is omitted.
  `OracleResultsPage.effective_filters` exposes the server-resolved duration
  filters and notice, and `list_results_iter` accepts an `on_page` callback.
  `effective_filters` is `None` when the server omits it, and each of its fields
  is optional. The TypeScript generated contract declares the same query
  parameters, and the package exports `oracleEffectiveFilters` and the
  `OracleEffectiveFilters` type to read the notice from the open response. See the
  [result-search guide](docs/oracle-result-search.md).

- Restrict Python source archives to declared Python source, tests, contracts,
  scripts and documentation, excluding Node dependencies and transient test output.

- Preserve the flat legacy shim published in Python 2.4.1 from merged
  [PR83](https://github.com/MangroveTechnologies/MangroveAI-SDK/pull/83) and
  retain the contract and serialization slice from closed
  [PR85](https://github.com/MangroveTechnologies/MangroveAI-SDK/pull/85) in
  [PR84](https://github.com/MangroveTechnologies/MangroveAI-SDK/pull/84).

- Refresh public contracts from the combined current X/Cambrian and developer
  contract source. Match the canonical trades schema without bars-only defaults;
  preserve explicit bars transport and optional signal capability metadata.
- Refresh the pinned REST request defaults to 25 for four on-chain and four
  strategy-workflow request bodies. Existing Python helpers retain their
  explicit published page sizes; optional TypeScript fields use the server
  default when omitted.

- Preserve the owner-scoped `strategies.local_deployment` snapshot read already
  published in Python 2.3.0, with matching TypeScript 1.2.0 `strategies.localDeployment` and
  current public-filtered contracts. Requires backend 7.11.0 or later serving acceptance.
- Match the reviewed API1525 source default of two consecutive losses in the
  synthetic execution-config responses. Callers may still set a different limit.
- Keep the published single-file `mangroveai` alias and its public class identity.
- Exercise actual installed wheel/source artifacts, public alias class identity
  and local snapshot/error preservation without invoking paid endpoints.


## [Earlier release notes]

### X post counts and the social signal category (targets 2.2.0, after 2.1.1)

- `client.social.get_x_post_counts(symbol, days_back, granularity, x_query)` reads
  `GET /api/v1/social/x-post-counts/{symbol}` and returns `XPostCountsResponse` with typed
  `XPostCountBucket` rows (`start`, `end`, `count`). These are the counts the x_attention signals read.
  `days_back` is 1-31; `x_query` is `"all"` or `"en_original"`. Counts are billed per X request and cached.
- `signals.list(category="social")` is documented; the server lists the X signals there.
- Contracts refreshed from MangroveAI#1493 (4b96fad6, current MangroveAI main plus X): one added path,
  one response model and the `social` category on the signals list; no other operation changed. TypeScript contract and coverage regenerated.
- New example `examples/x_attention_signals_demo.py`.

### Contracts refreshed from MangroveAI 6bd122c3 (7.11.5)

- The public REST input is now the OpenAPI 3.1 document (`components`, `requestBody`, a Bearer
  `MangroveBearer` scheme, `info.x-guidance`) in place of Swagger 2.0. Priced operations carry
  `x-payment-info` and a `402` response; 111 operations are declared this way. Anonymous
  signal-library reads (`GET /signals/`, `POST /signals/search`, `GET /signals/{signal_name}`) now
  declare no security, so the TypeScript `request()` no longer requires an API key for them.
- Oracle proxy contract: operations that never take an x402 payment lose their `402` response, and
  the remaining `402` descriptions describe the retail usage limit.
- Paths: added `GET /api/v1/strategies/{strategy_id}/local-deployment` (bound to
  `client.strategies.local_deployment`); removed the duplicate `POST /api/v1/backtests/`
  declaration (the single path is `POST /api/v1/backtests`). No SDK method called the removed path.
- Under the default `cooldown_model: "trades"` the execution-configuration schema no longer lists
  `cooldown_config`, `cooldown_bars`, `daily_momentum_limit` or `weekly_momentum_limit`; they are read
  only under `"bars"`. The `cooldown_model` effect text, the `BacktestRequest`/`BulkBacktestRequest`
  descriptions and the saved-strategy constraints schemas follow. The synthetic execution-config
  fixture matches.
- `BacktestRequest` and `BulkBacktestRequest` default `cooldown_bars`, `daily_momentum_limit` and
  `weekly_momentum_limit` to `None` and omit them from the request body; they are sent, with the
  existing deprecation warning, only when a caller sets them (the `bars` model). Constructing a
  request with defaults no longer emits those deprecation warnings.
- Generator: `type: [..., "null"]` with `x-nullable` renders one `null` member, and the Python
  binding inventory attributes `_v2_request` calls to `/api/v2` (`submit_async` and `poll_status`
  now bind to the v2 backtest operations). TypeScript contract and coverage regenerated.

### Documentation: Cambrian signals (one exit signal, six disabled)

- README section on the Cambrian-backed signals. `social_price_divergence` (`social` category) is
  documented as an exit for long positions, never an entry: it fires when close fell at least
  `min_drop_pct` over `window` bars while the mean `SocialNetBullShare` over the same bars stayed at
  or above its prior `window_baseline` mean. Defaults `window=7`, `min_drop_pct=3.0`,
  `window_baseline=60`. It needs no client-side data: the server attaches its columns in live
  evaluation and backtests when its Cambrian data support is enabled,
  and the catalogue marks it non-composable when the flag is off. `signals.evaluate` needs
  caller-supplied columns.
- The README states that `social_sentiment_surge`, `social_sentiment_capitulation`,
  `social_crowd_bullish`, `social_crowd_cooling`, `whale_share_divergence` and
  `holder_growth_trend` are disabled for new strategies (still executable for stored ones). They
  remain unavailable for new strategies until validated across market regimes. The connected
  catalogue supplies the current status and reason.
- New example `examples/cambrian_signals_demo.py`: lists the Cambrian signals and their status,
  reads `social_price_divergence`, then builds and backtests a strategy with an `rsi_cross_up`
  trigger, an `is_above_sma` filter and `social_price_divergence` as the exit, through existing
  methods only.
- No new method, model or endpoint, and no contract change.

### Python client contract repair (issue 66)

- Default and explicit HTTP timeouts are preserved at the real httpx boundary;
  invalid default timeouts fail locally. Development keys require an explicit
  development API origin and never fall back to production. Base overrides apply
  to v1 and v2 without replacing host-name fragments.
- Login accepts omitted or null legacy body refresh tokens. The same client
  retains scoped session cookies; refresh sends Cookie and X-CSRF-Token with no
  JSON body and refreshes an expired JWT once. API-key failures do not refresh.
- Position filters use the API's open_only parameter. The legacy closed filter
  operates on each returned page. Unsupported account updates, position-detail
  requests and crypto risk-analysis requests fail locally before HTTP.
- Usage responses reject malformed success envelopes. Non-JSON successes and
  redirects fail clearly; typed 402 errors, Retry-After, correlation IDs and quota
  resource fields are preserved without echoing reflected request credentials.
- Python 3.10 imports work; distribution name, import path and legacy shim remain
  compatible. Package metadata points to the actual public source repository.
- CI checks Python 3.10 and 3.12; both CI and the release gate exercise installed
  wheel and source archives against offline success/error/pagination fixtures.
- The usage-only first-call example uses private configuration. Mangrove owns
  trading limit and approval-policy enforcement; the SDK submits requests and
  preserves server decisions rather than implementing a separate policy.

### Strategy workflow (`client.strategy_workflow`)

- `client.strategy_workflow` calls MangroveAI's strategy tools, the same ones its
  assistant and its MCP server use: `load_skill`, `save_strategy`, `update_strategy`,
  `get_strategy`, `list_strategies`, `verify_strategy`, `get_execution_config_schema`,
  `screen_candidates`, `run_backtest`, `get_backtest`, `list_backtests`,
  `build_strategy_for_regime`, `find_sweep_runs`, `search_marketplace` and
  `get_marketplace_strategy`.
- `get_backtest_trades(backtest_id, offset=0, limit=100)` returns one page of a
  backtest's simulated trades (at most 500 per call), with `trade_count` for paging.
- `list_backtest_markets(asset)` lists the markets an asset can be backtested on.
- **Breaking:** `build_strategy_for_regime(asset, timeframe)` is now
  `build_strategy_for_regime(asset, candle_size=None)`. The candle size is optional;
  the server picks one when it is left out. Rename the argument in calling code.

### Strategy discovery and confirmed execution feedback

- Oracle experiment and result pages support the server's screening filters and
  validated complete-page iteration. `max_drawdown` is an explicit local filter;
  iteration errors are raised so callers cannot mistake partial results for a
  complete corpus.
- Stateless `evaluate_by_object()` accepts an optional confirmed-execution v2
  event batch and returns the hosted acknowledgment, active position IDs, and
  speculative position templates. Omitting the option preserves the legacy
  request body. Use this only with a deployed backend that implements the v2
  contract; it does not activate a strategy or submit broker orders.
- Retired Whale Alert and exchange-flow methods now fail locally with a clear
  error instead of making requests to removed routes.
- Oracle's generated OpenAPI contract now guards the data-query request and
  response models in CI. `OrderBy.dir` defaults to Oracle's `asc`; callers that
  omit `dir` now get ascending order, while an explicit `dir="desc"` is unchanged.
- The release workflow now requires dispatch from `main`, validates both
  distribution artifacts and the PyPI/tag version boundary before pushing a
  release tag, and prints the correct `pip install mangroveai` command.

### Removed (breaking)

- **Breaking:** `MarketSegment.market_era` is removed from the public model.
  `market_data.classify_market_segment()` no longer returns a market era, and code
  that reads `segment.market_era` must drop it.

### Fixed

- HTTP 422 (e.g. `INSUFFICIENT_HISTORY` from the market-regime methods) raises
  `ValidationError`, as their docstrings say, instead of a bare `APIError`.
  `ValidationError` subclasses `APIError`, so code catching `APIError` still catches it.

### Market regime for stocks, ETFs, commodities and bonds

- `market_data.get_market_regime()` and `market_data.classify_market_segment()` read
  the stocks, ETFs, commodities and bonds in Oracle's regime catalog (e.g. `"SPY"`,
  `"GOLD"`, `"CRUDE"`) as well as crypto; any other ticker is read as crypto.
- `MarketRegime.venue` and `MarketSegment.venue` name the price feed read: `binance`
  for crypto, `yahoo` for a listed stock, ETF or bond, `yahoofut` for a listed future,
  or a catalog window's exchange. `None` from a backend that predates them; the
  existing fields are unchanged.

### Market regime window

- `market_data.get_market_regime()` returns `regime.window` (`RegimeWindow`): the whole
  lookback in the sweep catalog's labels -- length, asset class, direction, volatility
  (low/medium/high for the class and length, or unscored), trend (clean/mixed/choppy),
  the volatility probabilities, and the return, realised volatility and R-squared.
  `None` from a backend that predates it; the existing fields are unchanged.

### Market data contracts (1.19.0 candidate)

- Add `crypto_assets.list_approved_assets(top_n=...)` and
  `crypto_assets.get_symbol_exchanges(symbol)`, preserving catalogue metadata.
- OHLCV preserves provider, daily interval, requested days and quality metadata.
  The backend returns UTC-ordered bars without filling gaps. Explicit segment date
  ranges accept daily history only; catalogue windows retain their stored interval.
- Benchmarks accept `base_token`, `quote_token` and `market_data_venue` and preserve
  requested versus actual coverage, gaps and partial-history flags. Returns keep
  both their numeric percentage and display string.
- Existing methods and asset-list approval defaults are retained. Asset symbols
  are URL-encoded in request paths.
- Deploy the matching backend, publish this candidate, then upgrade agent clients.
  Local wheel verification does not establish publication or deployment.

### Signals family contracts (1.18.0 candidate)

- Search defaults to `keywords` with 20 results, matching the shared backend Tool.
  Pass `search_type="name", limit=50` explicitly to retain those previous choices.
- Search accepts regime, role and category filters and returns `SignalSearchPage`
  with the actual page bounds, continuation and filter metadata.
- Matching defaults to threshold 0.3 and accepts intent, regime and role. Matching
  results preserve description, filter metadata and provider scores.
- Empty detail names are rejected before making a request; names are URL-encoded.
  Malformed detail/search/match responses produce safe `MalformedResponseError`s.
- Deploy the matching backend contract before publishing/installing this candidate.
  Agent clients using the completed family require SDK 1.18.0 or later.

### Added -- remaining canonical signal operations

- Add `signals.validate_params()`, `signals.evaluate_multiple_series()`,
  `signals.labels()`, `signals.playground_datasets()` and `signals.playground_data()`.
- Behavior and evaluation use the same server operations as Michael and hosted MCP.
  Each SDK method makes one request; a multi-series workflow does not separately bill
  its internal evaluations.
- Reject unsafe evaluation/validation path names before network access.
- Signal Python-code upload validation remains retired; `signals.validate()` retains
  the existing server 410 response for compatibility.

### Added -- signal listing filters and page metadata

- `signals.list()` and `signals.list_iter()` accept `regime_direction` and `role`
  alongside `category`. Values are forwarded unchanged; the server validates them.
- `signals.list()` returns `SignalListPage`, a `PaginatedResponse[Signal]` subclass,
  with optional typed `filter` metadata. Existing method names and requested page
  defaults remain unchanged. The server determines the effective page size.
- `PaginatedResponse` includes `has_more` and `next_offset` as serialized fields.
  Page metadata describes the received page; callers should fetch a new page rather
  than mutate a received page and expect its continuation to be recomputed.

### Fixed -- pagination no longer skips records under server page limits

- Iterators follow the server's `next_offset`. Where paging metadata is absent,
  continuation is derived from the number of returned rows, not the requested limit.
  For example, requesting 200 rows from a server that serves 50 continues at offset
  50 instead of skipping to 200. Each fetched page remains a separate billable call.
- Non-advancing pages raise `MalformedResponseError` instead of repeatedly fetching
  the same page. Invalid signal lists, records, and page metadata also raise this
  SDK error instead of appearing to be successful empty results.
- HTTP 400 and 503 continue to raise `ValidationError` and
  `ServiceUnavailableError`, respectively. A valid empty list remains successful.

The new filters require a backend serving the canonical signal-listing contract.
Release and adopt the fixed SDK before deploying the backend's 30-row page-limit
cutover: older clients can skip records after that change. Use the new filters only
once backend support is available. This SDK does not impose a 30-row ceiling.

### Added -- copilot agent capabilities as SDK methods

The six analysis tools the MangroveAI copilot uses are now public, authenticated,
billable REST routes, and each has an SDK method whose response fields, units and null
semantics match the copilot tool of the same name:

- `client.market_data.get_market_regime(asset, *, lookback_days=None)` -> `MarketRegime`
  (`GET /market-data/regime/{asset}`)
- `client.market_data.classify_market_segment(*, asset=, start_date=, end_date=, candle_size=, window_file=)`
  -> `MarketSegment` (`GET /market-data/segment`)
- `client.signals.query_signal_behavior(lookup, *, signal_type="FILTER", signal=, ...)`
  -> `SignalBehaviorResult` (`POST /signals/behavior`)
- `client.strategies.verify_strategy(strategy_id)` -> `StrategyVerification`
  (`GET /strategies/{id}/verify`)
- `client.config.get_execution_config_schema()` -> `ExecutionConfigSchema`
  (`GET /config/execution-config-schema`)
- `client.backtesting.get_benchmark(asset, start_date, end_date)` -> `Benchmark`
  (`GET /backtests/benchmark`)

Percent-typed values are on a 0-100 scale. Each call bills one `api_calls` unit on
success. **Requires the MangroveAI backend release that serves these routes** -- do
not publish this version before that backend is deployed to production.
### Fixed -- backtesting.get() parses stored run records

`GET /backtests/{id}` returns a stored run record (`id`, `status`, `metrics`,
`trade_history`, `error_message`, `config`, `start_date`, `end_date`, ...) with no
`success` field, but `BacktestResult.success` was required, so every
`client.backtesting.get()` on a real run raised a pydantic `ValidationError`.
`BacktestResult` now accepts both shapes and keeps its return type: `success` is
optional and derived from `status` for stored records (`completed` -> True,
`failed` -> False, in flight -> None), `error` comes from `error_message`,
`trade_count` from `trade_history`, and the record fields (`id`, `status`,
`asset`, `strategy_id`, `config`, `error_message`, `start_date`, `end_date`,
`initial_balance`) are typed. Run results that carry `success` parse as before.
### Fixed -- sieve_score() parses current Oracle responses

MangroveOracle retired SIEVE's 4-class outcome head (MangroveOracle #422: SIEVE
is a go/no-go gate and does not predict performance), so live responses carry
only `predictions[].binary`. `SievePrediction.four_class` was required, so every
live `client.oracle.sieve_score()` call raised a pydantic `ValidationError`
(and the live contract test `test_sieve_score_parses` has failed since). It is
now `dict[str, float] | None = None`: `None` on current responses, still parsed
from older deployments that send it. README and `examples/oracle_quickstart.py`
no longer gate on `four_class["winning"]`.

### Changed -- backtesting.run() is async-backed (no more 15s ceiling)

`backtesting.run()` keeps its blocking signature and `BacktestResult` return, but
now submits to the async surface (`POST /api/v2/backtests/`) and polls status
internally instead of riding the legacy synchronous route. The sync transport
carried a ~15s API-gateway budget, so cold long-window runs died as
`503 ENGINE_WARMING` / gateway 504s (MangroveAI#808). Long lookbacks now just
work. New optional kwargs: `poll_interval` (default 2.0s) and `timeout`
(default 600s, raises `TimeoutError`). Note: async status polls are metered at
$0.001 each, so a run costs a few tenths of a cent more than the old sync meter.
`run_bulk()` still rides the sync transport (no async bulk surface exists);
its docstring documents the budget and the `ENGINE_WARMING` retry contract.

### Added -- backtest archive/unarchive

Backtests are immutable historical records and are never deleted. Two new methods
hide/restore a run from the default history view (reversible):

- `client.backtesting.archive(backtest_id)` -> `BacktestArchiveResult`
- `client.backtesting.unarchive(backtest_id)` -> `BacktestArchiveResult`

(Requires the MangroveAI backend that serves `POST /api/v1/backtests/{id}/archive`.)

### Changed -- canonical `/api/v1/backtests` path for sync backtests

`client.backtesting.run / run_bulk / get / get_trades` now call the canonical
`/api/v1/backtests*` collection path (previously `/api/v1/backtesting/backtest*`,
which the backend retains as a deprecated alias). No change to method signatures,
arguments, or return types -- callers are unaffected.

### Added -- `client.defi` DeFiLlama Pro methods

Five new tier-gated methods on `client.defi` (require a Pro, Startup, or
Enterprise plan; unentitled plans get a 403 `AuthorizationError` with an
upgrade message):

- `get_token_unlocks()` -- token unlock schedules + supply metrics (supply-shock signal).
- `get_perp_funding()` -- aggregated DeFi perpetual funding rates.
- `get_treasuries()` -- protocol treasury holdings.
- `get_etf_flows()` -- crypto ETF net flows (institutional flow signal).
- `get_lending_borrow_rates()` -- lending-pool borrow rates.

Each returns a `{success, count, data}` envelope. New runnable example
`examples/defi_pro.py`. (The existing TVL/chain/stablecoin methods are
available on any plan and unchanged.)

These Pro methods are capped at **1,000 calls/account/month**; beyond the cap
they raise `RateLimitError` (HTTP 429, `quota_exceeded`). The example handles
both `AuthorizationError` (403) and `RateLimitError` (429).

### Added -- `client.oracle` full-surface coverage (closes gh #576)

Nine new methods + `list_results(experiment_id=None)` support, closing
the four Oracle-proxy regressions filed in MangroveAI gh #576.

Execution config:
- `exec_config_defaults()` -- canonical flat trading-defaults dict
  (risk management, position limits, volatility, etc.). Endpoint lives
  at `/oracle/exec-config/defaults`; the bare `/oracle/exec-config`
  was always a server SPA fallback, not a JSON endpoint.

Simulate (single-strategy runs without persisting):
- `simulate_run(request)` -- POST /oracle/simulate/run.
- `simulate_generate(request)` -- POST /oracle/simulate/generate.
- `simulate_presets()` -- GET /oracle/simulate/presets.
- `simulate_history(limit, offset)` -- GET /oracle/simulate/history.

Leaderboard (curated personas, not strategy ranking):
- `leaderboard()` -- returns `LeaderboardResponse` with
  `personas: list[LeaderboardPersona]`. Personas wrap the curated
  deployed strategies for the public dashboard.

Deployed strategies (live execution state surface):
- `list_deployed_strategies()` -- list curated strategies with
  account_value, num_open_positions, status, etc.
- `get_deployed_strategy_state(id)` -- live execution snapshot.
- `get_deployed_strategy_events(id, limit)` -- recent trade events.

### Changed -- `list_results(experiment_id=None)` now supported

`list_results` previously required `experiment_id` to avoid a
server-side 500 (Oracle's BQ ORDER BY fell through a DuckDB-quoted
literal that BigQuery rejected). MangroveOracle PR #237 fixes the
upstream bug, so the SDK now accepts `experiment_id=None` for the
broader cross-experiment view.

### Verified

`examples/oracle_full_surface_quickstart.py` exercises every new
method end-to-end against `api.mangrovedeveloper.ai` prod. See the PR
description for the full live output.

### Added -- `client.oracle` expanded with experiments + results + metadata

Twelve new methods on `OracleService` covering the experiments
lifecycle, paginated result reads, and the metadata catalogs.

Experiments lifecycle:
- `create_experiment(config)` -- create draft.
- `list_experiments()` -- summary view across the org.
- `get_experiment(id)` -- full config + progress.
- `update_experiment(id, config)` -- mutate while in draft (PUT replace).
- `delete_experiment(id)` -- tombstone + cancel in-flight children.
- `validate_experiment(id)` -- draft -> validated transition.
- `launch_experiment(id)` -- fan out to up to 99 child backtests.
- `pause_experiment(id)` -- halt fan-out without losing completed
  results.

Results:
- `list_results(experiment_id, limit, offset)` -- paginated read of
  wide-format Oracle backtest result rows.

Metadata catalogs (free):
- `list_datasets()` -- curated OHLCV snapshots (2246 datasets across
  asset/timeframe pairs at time of release).
- `list_signals()` -- signal catalog with typed param specs (223
  signals: trend / momentum / patterns / volume / volatility).
- `list_templates()` -- predefined strategy templates.

New Pydantic models in `mangrove_ai.models.oracle`: `ExperimentSummary`,
`ExperimentCreated`, `ExperimentStatus`, `ExperimentDeleted`,
`OracleResultsPage`. Experiment configs themselves stay
`dict[str, Any]` to track Oracle's `ExperimentConfig` shape without
forcing SDK bumps on cosmetic field additions.

New customer quickstart: `examples/oracle_experiments_quickstart.py`.

#### Server-side gaps observed during verification (filed separately)

- `GET /api/v1/oracle/exec-config` and `GET /api/v1/oracle/simulate`
  fall through to the static `index.html` instead of returning JSON.
- `GET /api/v1/oracle/results` (no `experiment_id`) returns 500.
- `GET /api/v1/oracle/experiments` and `GET /api/v1/oracle/simulate/history`
  intermittently 504 under load.
- `GET /api/v1/oracle/leaderboard` returns a personas shape, not the
  per-strategy ranking documented in `experiments.mdx`.

The `simulate` namespace and `exec_config` getter are deferred until
the proxy routing settles.


### Added -- `client.on_chain` expanded to full Nansen Pro coverage

Five new methods on `client.on_chain`, each POSTing a JSON body that mirrors
the upstream Nansen API shape so customers get the full filter / order_by
capability the Pro plan unlocks:

- `get_smart_money_historical_holdings(chains, date_from, date_to, filters, order_by, page, per_page)`
- `get_smart_money_dex_trades(chains, filters, order_by, page, per_page)`
- `get_smart_money_perp_trades(filters, order_by, page, per_page)` -- Hyperliquid
- `get_token_dex_trades(symbol, chain, date_from, date_to, filters, order_by, page, per_page)`
- `get_token_flows(symbol, chain, date_from, date_to, filters, order_by, page, per_page)`

The on-chain surface now totals **11 methods** (was 6). All Nansen routes
forward `filters` and `order_by` straight through to the upstream API --
e.g. restrict smart-money DEX trades to `Fund`-labelled wallets, sort by
`block_timestamp DESC`, bound `value_usd` min/max.

New Pydantic response models in `mangrove_ai.models.on_chain`:
`SmartMoneyHistoricalHoldingsResponse`, `SmartMoneyDexTradesResponse`,
`SmartMoneyPerpTradesResponse`, `TokenDexTradesResponse`, `TokenFlowsResponse`.

New customer quickstart: `examples/on_chain_nansen.py`.

### Fixed -- README on-chain availability

The README previously said `client.on_chain` was "defined but not yet
available -- raises `NotImplementedLayerError`." That has been incorrect
for months; the service exposes 6 working methods today, and this release
adds 5 more for 11 total.

## [1.0.0] - 2026-05-26

### Renamed (breaking)

- **PyPI distribution: `mangroveai` → `mangrove-ai`.** Install with
  `pip install mangrove-ai`. The old `mangroveai` package will receive a
  final 0.3.2 release containing only a `DeprecationWarning` and then
  stop receiving updates.
- **Python import: `from mangroveai import …` → `from mangrove_ai import …`.**
  (Python module names use underscores; PyPI distribution names use
  hyphens — same as `scikit-learn` → `import sklearn`.)
- **Repository: `MangroveTechnologies/MangroveAI-SDK` → `mangrove-ai-sdk`.**
  GitHub redirects old URLs.

Rationale: the old `mangroveai` package collided constantly with the
`MangroveAI` backend repo when navigating between them. The TypeScript
SDK already publishes as `@mangrove-ai/sdk`; this rename aligns Python
with the established brand convention.

### Migrating

```diff
- pip install mangroveai
+ pip install mangrove-ai
```
```diff
- from mangroveai import MangroveAI
+ from mangrove_ai import MangroveAI
```
The `MangroveAI` client class name is unchanged. Every other public
symbol is unchanged. Only the package and import names differ.

### Added

- `client.oracle` — `OracleService` covering the MangroveOracle endpoints
  reached via MangroveAI's reverse proxy:
  - `sieve_score(request)` — score up to 99 strategies through the
    Mangrove SIEVE classifier (binary + 4-class probabilities, with
    `model_version` + `code_version` provenance). Client-side enforces
    the 99-item cap before the request goes out.
  - `data_query(request)` — query the curated Oracle corpus (results /
    OHLCV) through the BigQuery proxy.
  - `backtest(request)`, `backtest_async(request)`, `backtest_poll(id)`,
    `backtest_bulk(request)` — full backtest surface against Oracle's
    engine.
- New Pydantic models under `mangrove_ai.models.oracle`: `SieveScoreRequest`,
  `SievePrediction`, `SieveScoreResponse`, `StrategyInput`, `RunInput`,
  `SignalSpec`, `DataQueryRequest`, `DataQueryResponse`, `DataQueryFilter`,
  `OracleBacktestRequest`, `OracleBulkBacktestRequest`,
  `OracleBacktestResult`, `OracleAsyncBacktestSubmission`,
  `OracleAsyncBacktestStatus`, `OracleBulkBacktestResult`. All re-exported
  from `mangrove_ai.models`.
- `examples/oracle_quickstart.py` — runnable end-to-end example
  exercising SIEVE → data_query → backtest.

### Production stability

- Project classifier promoted from `Development Status :: 3 - Alpha` to
  `Development Status :: 5 - Production/Stable`. The 1.0 release commits
  to semantic-versioning compatibility going forward.

## [0.3.0] - 2026-04-24

### Added

- `client.config` service with two methods:
  - `trading_defaults()` — full nested `trading_defaults.json` contents from the server.
  - `execution_defaults()` — the flattened execution config the server applies by default.
- Both endpoints are unauthenticated (non-secret public configuration). Backed by
  MangroveAI's new `/api/v1/config/trading-defaults` and `/api/v1/config/execution-defaults`
  routes (MangroveAI #437).

### Changed

- `BacktestRequest` and `BulkBacktestRequest`: trading-config fields that used to be
  required now accept `None` and fall back to the server's `trading_defaults.json`.
  Only `asset` / `interval` / `strategy_json` (and `start_date` / `end_date` on bulk)
  stay required. Explicit values still take precedence.
- Relaxed fields: `initial_balance`, `min_balance_threshold`, `min_trade_amount`,
  `max_open_positions`, `max_trades_per_day`, `max_risk_per_trade`,
  `max_units_per_trade`, `max_trade_amount`, `volatility_window`, `target_volatility`.
- Callers that still pass explicit values work exactly as before — this is a
  relax, not a breaking change.

## [0.2.0] - 2026-04-22

### Added

- `cooldown_config` field on `BacktestRequest` and `BulkBacktestRequest` -- a dict keyed by primary
  timeframe (e.g. `"5m"`, `"15m"`, `"1h"`, `"1d"`) where each value carries `max_hold_time_hours`,
  `short_loss_limit`, `long_loss_limit`, `short_window_bars`, and `long_window_bars`. This is the
  preferred replacement for the old flat cooldown fields.

### Deprecated

- Top-level fields `cooldown_bars`, `daily_momentum_limit`, `weekly_momentum_limit`, and
  `max_hold_time_hours` on `BacktestRequest` and `BulkBacktestRequest`. These fields continue to
  work and are forwarded to the API during the 90-day grace period, but will be removed in a future
  major version. Use `cooldown_config` instead. A `DeprecationWarning` is emitted at model
  construction time when any of these fields are set.

---

## [0.1.0] - 2026-04-12

### Added

**Layer 1 -- MangroveAI Core API (45 methods)**
- `client.auth` -- login, refresh, API key management (5 methods)
- `client.strategies` -- CRUD, status updates, execution state (8 methods)
- `client.backtesting` -- sync, async, bulk backtesting with polling (7 methods)
- `client.signals` -- discovery, search, match, evaluate, validate (7 methods)
- `client.crypto_assets` -- assets, exchanges, OHLCV, market data, trending (8 methods)
- `client.execution` -- accounts, positions, trades, strategy evaluation (8 methods)
- `client.docs` -- documentation listing and content (2 methods)

**Layer 2 -- Knowledge Base API (15 methods)**
- `client.kb.documents` -- document listing, content, sections (3 methods)
- `client.kb.search` -- full-text search with BM25 ranking (1 method)
- `client.kb.tags` -- tag listing and filtering (2 methods)
- `client.kb.glossary` -- glossary terms and backlinks (3 methods)
- `client.kb.signals` -- signal metadata from KB (2 methods)
- `client.kb.indicators` -- indicator metadata from KB (2 methods)
- `client.kb.compute` -- x402 paid signal/indicator computation (2 methods)

**Layer 3 -- Stubs (12 methods)**
- `client.on_chain` -- smart money, whale activity, exchange flows (6 methods, raises NotImplementedLayerError)
- `client.defi` -- protocol TVL, chain TVL, stablecoin metrics (3 methods, raises NotImplementedLayerError)
- `client.social` -- sentiment, mentions, influence scoring (3 methods, raises NotImplementedLayerError)

**Infrastructure**
- Transport layer with httpx, retry logic, and exponential backoff
- Auth strategies: API key, JWT with auto-refresh, x402 wallet, NoAuth
- Environment auto-detection from API key prefix (dev/prod)
- Multi-service routing (MangroveAI API + KB API with separate base URLs)
- PaginatedResponse with auto-pagination iterators
- Custom exception hierarchy matching server error format
- MockTransport for unit testing
- 41 Pydantic v2 response/request models with forward compatibility (extra="allow")
- 72 unit tests, 24 integration tests against live API
- Quickstart example verified against production
