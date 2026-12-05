from __future__ import annotations

from typing import Any

from ..exceptions import ConfigurationError, NotImplementedLayerError
from ..models.execution import (
    Account,
    BulkEvaluateResult,
    CreateAccountRequest,
    EvaluateResult,
    ExitQuoteRequest,
    ExitQuoteResponse,
    PaperCostQuoteRequest,
    PaperCostQuoteResponse,
    ExternalExecutionRequest,
    PortfolioResponse,
    Position,
    Trade,
)
from ._base import BaseService

# Server-side cap on `get_portfolio` strategy_ids per request. Enforced
# client-side too so callers fail fast with ValueError instead of an
# HTTP 400.
PORTFOLIO_MAX_IDS_PER_REQUEST = 100


class ExecutionService(BaseService):
    """Trading accounts, positions, trades, and strategy evaluation."""

    def list_accounts(self, *, account_type: str | None = None) -> list[Account]:
        """List trading accounts.

        Args:
            account_type: Filter by "paper" or "live".
        """
        params: dict[str, Any] = {}
        if account_type is not None:
            params["account_type"] = account_type
        data = self._request("GET", "/execution/accounts", params=params or None)
        items = data if isinstance(data, list) else data.get("accounts", data)
        return [Account.model_validate(a) for a in items]

    def create_account(self, request: CreateAccountRequest) -> Account:
        """Create a new trading account.

        Args:
            request: Account configuration.
        """
        return self._request_model(
            "POST", "/execution/accounts", Account,
            json=request.model_dump(exclude_none=True),
        )

    def get_account(self, account_id: str) -> Account:
        """Get account details by ID."""
        return self._request_model("GET", f"/execution/accounts/{account_id}", Account)

    def update_account(self, account_id: str, **kwargs: Any) -> Account:
        """Unsupported: the current API has no account-update operation."""
        raise NotImplementedLayerError(
            "Account updates are not supported by the current API. No request was sent."
        )

    def list_positions(
        self,
        *,
        account_id: str | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 100,
        open_only: bool | None = None,
        strategy_id: str | None = None,
        asset: str | None = None,
    ) -> list[Position]:
        """List positions with optional filters.

        Args:
            account_id: Filter by account.
            status: Compatibility filter, "open" or "closed". Closed filters
                the returned server page locally; it may contain fewer than
                limit rows. Pagination offsets still refer to all matching
                server rows, not just closed positions.
            skip: Pagination offset.
            limit: Max results.
            open_only: The API's own filter: True returns open positions;
                False returns open and closed positions. Defaults to True.
            strategy_id: Filter by strategy.
            asset: Filter by asset.
        """
        if status not in {None, "open", "closed"}:
            raise ConfigurationError("Position status must be 'open' or 'closed'.")
        if open_only is not None and type(open_only) is not bool:
            raise ConfigurationError("open_only must be a boolean.")
        if status is not None and open_only is not None and open_only != (status == "open"):
            raise ConfigurationError("status and open_only describe conflicting position filters.")
        effective_open_only = open_only if open_only is not None else status != "closed"
        params: dict[str, Any] = {"skip": skip, "limit": limit, "open_only": str(effective_open_only).lower()}
        if account_id is not None:
            params["account_id"] = account_id
        if strategy_id is not None:
            params["strategy_id"] = strategy_id
        if asset is not None:
            params["asset"] = asset
        data = self._request("GET", "/execution/positions", params=params)
        rows = data if isinstance(data, list) else data.get("positions", data)
        positions = [Position.model_validate(position) for position in rows]
        return [position for position in positions if not position.open] if status == "closed" else positions

    def get_position(self, position_id: str) -> Position:
        """Unsupported: use the paged list_positions resource."""
        raise NotImplementedLayerError(
            "The current API has no position-detail endpoint. "
            "Use list_positions() and inspect its page. No request was sent."
        )

    def list_trades(
        self,
        *,
        account_id: str | None = None,
        asset: str | None = None,
        outcome: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Trade]:
        """List trade history with optional filters.

        Args:
            account_id: Filter by account.
            asset: Filter by asset symbol.
            outcome: Filter by "win" or "loss".
            skip: Pagination offset.
            limit: Max results.
        """
        params: dict[str, Any] = {"skip": skip, "limit": limit}
        if account_id is not None:
            params["account_id"] = account_id
        if asset is not None:
            params["asset"] = asset
        if outcome is not None:
            params["outcome"] = outcome
        data = self._request("GET", "/execution/trades", params=params)
        if isinstance(data, list):
            return [Trade.model_validate(t) for t in data]
        return [Trade.model_validate(t) for t in data.get("trades", data)]

    def paper_cost_quote(self, request: PaperCostQuoteRequest | dict[str, Any]) -> PaperCostQuoteResponse:
        """Get fresh paper fill economics for an entry, protective exit or manual exit.

        The engine owns venue schedules, rolling tiers, slippage and the cash floor.
        A response reason is not a zero-cost quote. This method does not execute.
        """
        return self._request_model(
            "POST", "/execution/paper-cost-quote", PaperCostQuoteResponse,
            json=request if isinstance(request, dict) else request.model_dump(exclude_none=True),
        )

    def exit_quote(self, request: ExitQuoteRequest) -> ExitQuoteResponse:
        """Ask Mangrove for a strictly profitable modeled long-spot sell limit.

        The executor supplies confirmed entry cash flow, remaining quantity, a
        fresh bid, and bounded venue costs. The response is an arithmetic quote.
        Receipt verification and placing an order are separate operations.
        """
        return self._request_model(
            "POST", "/execution/exit-quote", ExitQuoteResponse,
            json=request.model_dump(exclude_unset=True),
        )

    def evaluate(self, strategy_id: str, *, persist: bool = True) -> EvaluateResult:
        """Evaluate a strategy against current market data.

        ``persist=True`` books engine-owned simulated fills. External venue
        executors must use caller-owned evaluation with their confirmed ledger;
        a generated order's ``filled`` status is not a venue confirmation.

        Args:
            strategy_id: UUID of the strategy.
            persist: Whether to persist orders/positions/trades.
        """
        data = self._request("POST", f"/execution/evaluate/{strategy_id}", json={"persist": persist})
        return EvaluateResult.model_validate(data)

    def evaluate_by_object(
        self,
        strategy: dict[str, Any],
        *,
        persist: bool = False,
        open_positions: list[dict[str, Any]] | None = None,
        external_execution: ExternalExecutionRequest | dict[str, Any] | None = None,
    ) -> EvaluateResult:
        """Evaluate an inline strategy object without persisting it first.

        Useful for:
          - Testing draft strategies before saving to MangroveAI.
          - One-off evaluations against modified parameters.
          - Dry-runs with hand-tuned ``execution_state``.
          - Caller-owned ticking: pass actual ``open_positions`` and account
            balances. The engine evaluates exits without booking venue fills.
            Returned ``open_positions`` retains that confirmed book. New entry
            templates are in ``proposed_positions`` and exit estimates are in
            ``proposed_closes``; both have ``execution_confirmed=False``.

        Retain returned risk state and candle cursors, but overlay actual ledger
        balances and positions before the next evaluation. Include confirmed net
        closes in ``strategy['closed_positions']`` and explicitly mark a complete
        initial history with ``strategy['closed_positions_bootstrap_complete']``.
        The trades model holds new entries until that history is acknowledged,
        while continuing exits. For a new inline draft, explicitly send an empty
        ``closed_positions`` list and set the complete-history marker to True.
        These fields belong inside the strategy, not the outer request. Retry
        delivery with stable position IDs until acknowledged in risk state.
        Include each close's recorded ``entry_timestamp`` so the engine can
        exclude exposure opened before a pause, even after that pause expires.
        If risk state reports ``close_entry_provenance_incomplete``, replay the
        complete confirmed history with entry times and the bootstrap marker.
        A proposed or rejected order must never become a confirmed close.

        Args:
            strategy: Strategy dict — at minimum ``asset``, ``rules``,
                ``execution_config``, ``execution_state`` (with
                ``cash_balance`` / ``account_value`` /
                ``total_trades`` / ``num_open_positions``).
            persist: Persist orders/positions if the evaluation fires
                — defaults to False because object-based evaluation is
                typically dry-run. Not allowed together with
                ``open_positions`` (caller-owned state; the API rejects
                the combination).
            open_positions: Authoritative caller-owned open positions, including
                resting brackets. Pass ``[]`` for a confirmed empty book. Only
                actual executor fills create or close positions in this list.
            external_execution: Optional v2 confirmed-execution event
                batch. When supplied, it is sent as the top-level
                ``external_execution`` envelope. The response acknowledgment
                is retained in ``result.execution_state`` and is also
                available as the typed ``result.external_execution_ack``.
                Omit it to preserve the existing request body exactly.
        """
        body: dict[str, Any] = {"strategy": strategy, "persist": persist}
        if open_positions is not None:
            body["open_positions"] = open_positions
        if external_execution is not None:
            event_batch = (
                external_execution
                if isinstance(external_execution, ExternalExecutionRequest)
                else ExternalExecutionRequest.model_validate(external_execution)
            )
            # Keep null `occurred_at` fields: the hosted contract requires the
            # field to be explicit even when the broker timestamp is unknown.
            body["external_execution"] = event_batch.model_dump(mode="json")
        return self._request_model(
            "POST", "/execution/evaluate",
            EvaluateResult,
            json=body,
        )

    def evaluate_bulk(
        self,
        *,
        strategy_ids: list[str] | None = None,
        strategy_configs: list[dict[str, Any]] | None = None,
        persist: bool = False,
    ) -> BulkEvaluateResult:
        """Evaluate many strategies in one call with shared market-data fetches.

        The server fetches OHLCV once per unique ``(asset, timeframe)``
        across the batch and reuses it for every strategy that needs
        it — the round-trip cost stays roughly flat with N for
        homogeneous portfolios. Per-strategy failures are captured in
        ``results[i].error`` without aborting the batch.

        Either ``strategy_ids`` (DB UUIDs) or ``strategy_configs``
        (inline dicts) — or both — must be supplied. Inline configs
        bypass the DB and require the full strategy shape
        (``asset``, ``rules``, ``execution_config``, ``execution_state``).

        Each inline config may carry authoritative ``open_positions`` (explicit
        ``[]`` when flat), ``closed_positions`` and a
        ``closed_positions_bootstrap_complete`` marker. Returned positions stay
        confirmed; proposed entries and closes are separate fields, exactly as
        in ``evaluate_by_object``. Overlay actual fills before the next call.
        Trades-model entries require acknowledged initial history, even when
        ``open_positions`` is omitted. A new inline draft can attest an empty
        complete history explicitly.
        Caller-owned positions are not allowed with ``persist=True``.

        Args:
            strategy_ids: UUIDs to load from the strategy table.
            strategy_configs: Inline strategy dicts to evaluate
                (optionally each carrying ``open_positions``).
            persist: Persist orders/positions per strategy.

        Raises:
            ValueError: If neither ``strategy_ids`` nor
                ``strategy_configs`` is supplied.
        """
        if not strategy_ids and not strategy_configs:
            raise ValueError(
                "Provide at least one of `strategy_ids` or `strategy_configs`"
            )
        body: dict[str, Any] = {"persist": persist}
        if strategy_ids:
            body["strategy_ids"] = strategy_ids
        if strategy_configs:
            body["strategy_configs"] = strategy_configs
        return self._request_model(
            "POST", "/execution/evaluate/bulk",
            BulkEvaluateResult,
            json=body,
        )

    def get_portfolio(self, strategy_ids: list[str]) -> PortfolioResponse:
        """Batch-read dashboard data for N strategies in one call.

        Returns name + asset + status + execution_state + open-position
        count + last 5 trades per strategy. Designed for UI cards that
        render multiple strategies — collapses the N+1 fan-out into
        one batched DB read on the server side.

        Args:
            strategy_ids: UUIDs to fetch. Max 100 per request.

        Raises:
            ValueError: If ``strategy_ids`` is empty or exceeds the
                100-ID server cap.
        """
        if not strategy_ids:
            raise ValueError("strategy_ids must be non-empty")
        if len(strategy_ids) > PORTFOLIO_MAX_IDS_PER_REQUEST:
            raise ValueError(
                f"Max {PORTFOLIO_MAX_IDS_PER_REQUEST} strategy_ids per "
                f"request, got {len(strategy_ids)}"
            )
        # Server accepts both CSV and repeated query params. CSV is
        # the more compact wire format.
        return self._request_model(
            "GET", "/execution/portfolio",
            PortfolioResponse,
            params={"strategy_ids": ",".join(strategy_ids)},
        )

    def paper_start(self, strategy_id: str, *, controller_id: str, request_id: str,
                    interval_seconds: int) -> dict[str, Any]:
        from uuid import UUID
        sid = str(UUID(strategy_id))
        return self._paper_request(f"/execution/paper/{sid}/start", request_id, {
            "controller_id": controller_id, "request_id": request_id,
            "interval_seconds": interval_seconds,
        })

    def paper_pause(self, strategy_id: str, *, controller_id: str, request_id: str,
                    payment_operation_id: str | None = None) -> dict[str, Any]:
        from uuid import UUID
        sid = str(UUID(strategy_id))
        return self._paper_request(f"/execution/paper/{sid}/pause", payment_operation_id or request_id, {
            "controller_id": controller_id, "request_id": request_id,
        })

    def paper_tick(self, strategy_id: str, *, controller_id: str, run_id: str, slot: int) -> dict[str, Any]:
        from uuid import UUID
        sid = str(UUID(strategy_id))
        from uuid import NAMESPACE_URL, uuid5
        operation_id = str(uuid5(NAMESPACE_URL, f"paper:{run_id}:{slot}"))
        return self._paper_request(f"/execution/paper/{sid}/tick", operation_id, {
            "controller_id": controller_id, "run_id": run_id, "slot": slot,
        })

    def paper_status(self, strategy_id: str) -> dict[str, Any]:
        from uuid import UUID
        return self._request("GET", f"/execution/paper/{UUID(strategy_id)}")

    def _paper_request(self, path: str, operation_id: str, body: dict[str, Any]) -> dict[str, Any]:
        return self._transport.request(
            "POST", path, json=body,
            headers={"X-Payment-Operation-Id": operation_id},
        ).json()
