# Shared MangroveAI contracts

These are pinned generation inputs and synthetic HTTP fixtures for the Python
and TypeScript clients. `provenance.json` records the backend source commit,
source hashes and exported-document hashes. No real user, API key, session token
or account record belongs here.

The V3 strategy handoff inputs are from the offline backend source recorded in
`provenance.json`. The clients pass `source_data_file_path` when saving a run
and preserve explicit zero opening cash or asset units in a V3 backtest. The
server validates both balances and returns the opening balances it used. The
export also picks up intervening public backend changes since the previous SDK
snapshot. The Oracle proxy contract is unchanged. Ship after the V3 handoff API
is deployed.

The preceding inputs were an offline export of clean MangroveAI 7.14.0 release
source commit `806feb9b62f9f612455d60e3dc8d6205ce3579ce` on `main`. The source contains
https://github.com/MangroveTechnologies/MangroveAI/pull/1693 and
https://github.com/MangroveTechnologies/MangroveAI/pull/1694.
The inputs add fresh paper fill quotes, exact cash-floor semantics and explicit
execution venue propagation. The default and bars response fixtures match the
same source's producer service. The Oracle proxy contract is unchanged. Publish
no SDK version with these inputs until MangroveAI 7.14.0 is deployed.

The Bitcoin market-data refresh is exported from clean API source
`1812a42cbb6d0754c55c93af99ae81c03e9e33fc`. It adds four public GET operations:
order-book snapshot, order-book history, trade flow, and reported Hyperliquid
liquidation levels. Nullable quote fields, quality counts, and bounded coverage
come from their canonical operation response schemas. `liquidation-levels-page.json`
is synthetic and is shared by Python and TypeScript source and installed-package
tests; its addresses do not identify the live acceptance sample.

The full source export also carries merged base changes since the preceding
input: free-tool payment metadata on 24 existing route variants and optional
`data_unavailable` fields on two evaluation response models. No existing route is
removed. The Oracle proxy and execution-configuration documents are unchanged.
The exported source and tests do not establish deployment or SDK publication.

`openapi.json` preserves the registered RESTX v1/v2 contract in its public OpenAPI 3.1 projection,
including the source-declared x402 alternatives and payment metadata.
`oracle-proxy-openapi.json` uses OpenAPI 3.1 and describes only upstream paths
reachable through the actual MangroveAI proxy allowlist and forwarded methods.
Its servers point at MangroveAI, not private upstream deployment hosts.

`execution-config.schema.json` is the backend's normalized authoring schema,
derived from its parameter metadata, defaults and shared required-field
declarations. The REST and MCP transport projections preserve accepted legacy
objects; `x-mangrove-authoring-schema` carries authoring guidance separately.
Nested schema guidance does not imply that the HTTP boundary validates every
nested field. Python exposes the additive schema from an explicit configuration
request; TypeScript exports its generated `ExecutionConfiguration` type and
retains a legacy-object transport escape hatch. Neither client automatically
fetches configuration or runs trading-risk validation.

`ExecutionConfiguration` names `cooldown_model` and the partial `circuit_breaker`
object, including its nine server-declared controls. Python preserves their
defaults and nested glossary in the explicit schema response. The default trades
schema omits the four bars-only keys (`cooldown_config`, `cooldown_bars`,
`daily_momentum_limit`, `weekly_momentum_limit`), matching the canonical server.
Explicit bars/legacy objects remain transport-compatible. The shared default
fixture comes from the offline producer service identified in `provenance.json`; the separate bars fixture
comes from the same service with explicit `cooldown_model="bars"` and verifies
legacy response compatibility without claiming a public mode selector. Both
fixtures carry the producer's default of three consecutive losses. These authoring
declarations do not add a client-side trading gate; the legacy transport escape
hatch and server-owned risk decisions remain unchanged.

The reviewed producer candidate defaults new strategies to
`volatility_tolerance=0.75` and `reward_basis="net_execution_costs"`.
A new unseeded v2 backtest with no stated fee, slippage, or execution-cost
profile uses the server's venue fee schedule and volume-based slippage, with
a 5 bps per-fill cost floor. Explicit flat costs and saved fee settings retain
their meaning. Seeded positions without a historical cost ledger retain fixed
costs, and the response discloses that choice. Live fixed-cost evaluation still
resolves an unstated fee from `net_execution_defaults.taker_fee_rate` (0.008)
and runs without network fees unless requested. Native Oracle replays additionally accept a historical profile in
`execution_config.execution_costs`; the translated helpers do not forward that
profile or `replay_policy`. These inputs belong to Mangrove's calculation, not an SDK
estimate. The SDK does not invent a zero fee or derive a stop locally.
Existing stored strategies retain their legacy policy until explicitly migrated.
Caller-owned positions using the protected policy supply signed confirmed
`entry_cash_flow` including entry costs and the actual held quantity.
Source declarations do not establish serving rollout or published package support.

The authenticated `POST /api/v1/execution/exit-quote` contract accepts exact
decimal strings and requires both base-fee bounds. The optional `max_fills`
bounds the fills the server reserves cash rounding for; the server default is 50. Both SDKs send the strings
unchanged and preserve the server's result. The shared fixture represents a
candidate bid below the minimum profitable sell limit.

`local-deployment-not-ready.json` is a synthetic stored strategy snapshot with
explicit legacy execution settings, including a loss limit of four. That stored
value is not the current server default.

`coverage.json` enumerates every generated REST operation, response modelling
status and matching direct Python transport bindings. Python wrappers delegating
to another method are not separate routes; an empty direct-binding list is not
proof that Python cannot call an operation. The legacy KB host and MCP protocol
are separate surfaces. Canonical knowledge routes on MangroveAI remain in the
registered REST contract.

The pinned REST contract declares a default page size of 25 for four on-chain
query bodies and four strategy-workflow request bodies. These defaults apply
when a request omits the field. Existing Python helpers still send their
published explicit page sizes, including 100 on the affected methods, so this
input refresh does not change their behavior. TypeScript's optional request
fields continue to leave the server default in control when omitted.

Canonical workflow bodies use the actual server JSON Schema stored in
`x-mangrove-request-schema`, including canonical authoring unions.
`x-mangrove-raw-json` marks unconstrained serializer values. Opaque response
envelopes remain `unknown` in TypeScript. In particular, some retail Oracle
adapters transform upstream envelopes; their upstream declarations are evidence,
not a false promise that all callers receive that shape.

Generation preserves schema declarations, not live market/account state or
trading policy. Mangrove owns deterministic risk management based on live market
and account conditions; clients submit requests and preserve service decisions.
These fixtures test transport and client contracts. They do not verify that all
execution paths enforce that product responsibility.

## Updating the inputs

1. Export the current backend into a review directory using its
   `scripts/export_developer_contracts.py`. It blocks networking and uses the
   actual application factory without executing business handlers.
2. Run `python3 scripts/generate_typescript_contract.py --check-api-contract-dir
   <export-directory> --check`. A difference identifies drift for review.
3. Review the schema and capability changes. Copy all three reviewed exports and
   their provenance into this directory; keep private upstream source schemas
   in the backend repository.
4. Run `python3 scripts/generate_typescript_contract.py`, inspect the generated
   type and coverage diff, then run the package checks. Regenerate after
   integrating Python SDK changes so its direct-binding inventory is current.
5. Update the backend's committed generation snapshots from the same exports.
   Its source/snapshot test and the SDK input/type check must both pass.

The built wheel and npm tarball must consume the same HTTP fixtures. Tests
should exercise their actual transport, pagination and error handling, rather
than silently restating hand-written response assumptions in isolated models.
Package releases, registry readbacks, consumer adoption and deployed acceptance
are separate from a passing local generation check.

The current declaration includes the three public HelpBot routes even when the
exporter's execution flag is disabled. TypeScript's generic JSON transport
accepts the two JSON operations and rejects the declared SSE operation before
sending a request. Redirect-only declarations are also refused before transport;
JSON successes and opaque JSON declarations remain usable. Python has no dedicated
HelpBot service in its direct-binding inventory. These statements describe client
coverage, not provider activation or live HelpBot acceptance.

The async status contract is generated from [API1591](https://github.com/MangroveTechnologies/MangroveAI/pull/1591) source `64b6ade3`.
Python `poll_status` and TypeScript `backtesting.getStatus` expose the server's
nullable `verdict` and `failed_checks`; the latter distinguishes `[]` (PASS)
from `null` (no threshold evaluation). Older servers may omit both fields.
Verdicts remain strings so future server outcomes are preserved. Neither client
recomputes trading policy from metrics. Merge that API PR before this SDK follow-up;
package publication and API deployment require separate approval.
