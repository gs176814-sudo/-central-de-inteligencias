"""Deterministic, in-memory spot paper broker.

This module never connects to an exchange and cannot submit real orders.
Prices must be supplied explicitly as MarketDataSnapshot values.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN
from enum import Enum
from typing import Dict

from central.models import MarketDataSnapshot, MarketType, OrderIntent, OrderSide


ZERO = Decimal("0")
PRICE_KEY = "last"


class PaperOrderStatus(str, Enum):
    FILLED = "filled"
    REJECTED = "rejected"


@dataclass(frozen=True)
class PaperFill:
    order_id: str
    client_order_id: str
    venue: str
    symbol: str
    side: str
    quantity: Decimal
    price: Decimal
    fee: Decimal
    status: PaperOrderStatus
    reason: str = ""


@dataclass
class PaperPosition:
    symbol: str
    quantity: Decimal = ZERO
    average_entry: Decimal = ZERO
    realized_pnl: Decimal = ZERO


class PaperBroker:
    """Spot-only paper ledger with explicit fees, slippage and idempotency."""

    def __init__(
        self,
        *,
        initial_cash: Decimal = Decimal("10000"),
        fee_rate: Decimal = Decimal("0.001"),
        slippage_rate: Decimal = Decimal("0.0005"),
    ) -> None:
        if initial_cash <= ZERO:
            raise ValueError("initial_cash must be positive")
        if fee_rate < ZERO or slippage_rate < ZERO:
            raise ValueError("fee and slippage rates cannot be negative")
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.fee_rate = fee_rate
        self.slippage_rate = slippage_rate
        self.positions: Dict[str, PaperPosition] = {}
        self.fills: Dict[str, PaperFill] = {}
        self._next_order = 1

    @staticmethod
    def _price(snapshot: MarketDataSnapshot) -> Decimal:
        raw = snapshot.values.get(PRICE_KEY)
        try:
            price = Decimal(str(raw))
        except Exception as exc:
            raise ValueError("market snapshot must contain a valid 'last' price") from exc
        if not price.is_finite() or price <= ZERO:
            raise ValueError("market price must be finite and positive")
        return price

    def submit(
        self,
        intent: OrderIntent,
        snapshot: MarketDataSnapshot,
        *,
        client_order_id: str,
    ) -> PaperFill:
        if not client_order_id or not client_order_id.strip():
            raise ValueError("client_order_id is required for idempotency")
        if client_order_id in self.fills:
            existing = self.fills[client_order_id]
            if (existing.symbol, existing.side, existing.quantity, existing.venue) != (
                intent.instrument.symbol, intent.side.value, intent.quantity, intent.venue
            ):
                raise ValueError("client_order_id already belongs to a different order")
            return existing
        if intent.instrument.market_type is not MarketType.SPOT:
            raise ValueError("paper broker currently supports SPOT only")
        if intent.venue != snapshot.venue or intent.instrument.symbol != snapshot.symbol:
            raise ValueError("market snapshot does not match order venue and symbol")
        if intent.order_type.lower() not in {"market", "limit"}:
            raise ValueError("only market and limit orders are supported")
        market_price = self._price(snapshot)
        if intent.order_type.lower() == "limit":
            limit = intent.limit_price
            if limit is None or limit <= ZERO:
                raise ValueError("limit order requires a positive limit_price")
            if intent.side is OrderSide.BUY and market_price > limit:
                return self._reject(client_order_id, intent, "limit price not reached")
            if intent.side is OrderSide.SELL and market_price < limit:
                return self._reject(client_order_id, intent, "limit price not reached")
            fill_price = market_price
        else:
            direction = Decimal("1") if intent.side is OrderSide.BUY else Decimal("-1")
            fill_price = market_price * (Decimal("1") + direction * self.slippage_rate)

        notional = intent.quantity * fill_price
        fee = notional * self.fee_rate
        position = self.positions.setdefault(intent.instrument.symbol, PaperPosition(intent.instrument.symbol))

        if intent.side is OrderSide.BUY:
            total_cost = notional + fee
            if total_cost > self.cash:
                return self._reject(client_order_id, intent, "insufficient paper cash")
            new_qty = position.quantity + intent.quantity
            position.average_entry = (
                (position.quantity * position.average_entry + notional) / new_qty
            )
            position.quantity = new_qty
            self.cash -= total_cost
        else:
            if intent.quantity > position.quantity:
                return self._reject(client_order_id, intent, "insufficient paper position")
            proceeds = notional - fee
            position.realized_pnl += (
                (fill_price - position.average_entry) * intent.quantity - fee
            )
            position.quantity -= intent.quantity
            if position.quantity == ZERO:
                position.average_entry = ZERO
            self.cash += proceeds

        fill = PaperFill(
            order_id=f"paper-{self._next_order}",
            client_order_id=client_order_id,
            venue=intent.venue,
            symbol=intent.instrument.symbol,
            side=intent.side.value,
            quantity=intent.quantity,
            price=fill_price,
            fee=fee,
            status=PaperOrderStatus.FILLED,
        )
        self._next_order += 1
        self.fills[client_order_id] = fill
        return fill

    def _reject(self, client_order_id: str, intent: OrderIntent, reason: str) -> PaperFill:
        fill = PaperFill(
            order_id=f"paper-{self._next_order}",
            client_order_id=client_order_id,
            venue=intent.venue,
            symbol=intent.instrument.symbol,
            side=intent.side.value,
            quantity=intent.quantity,
            price=ZERO,
            fee=ZERO,
            status=PaperOrderStatus.REJECTED,
            reason=reason,
        )
        self._next_order += 1
        self.fills[client_order_id] = fill
        return fill

    def equity(self, snapshots: dict[str, MarketDataSnapshot]) -> Decimal:
        total = self.cash
        for symbol, position in self.positions.items():
            if position.quantity == ZERO:
                continue
            snapshot = snapshots.get(symbol)
            if snapshot is None:
                raise ValueError(f"missing mark-to-market snapshot for {symbol}")
            if snapshot.venue not in {"binance", "paper"} or snapshot.symbol != symbol:
                raise ValueError("invalid mark-to-market snapshot")
            total += position.quantity * self._price(snapshot)
        return total

    def summary(self, snapshots: dict[str, MarketDataSnapshot]) -> dict:
        equity = self.equity(snapshots)
        return {
            "initial_cash": str(self.initial_cash),
            "cash": str(self.cash),
            "equity": str(equity),
            "realized_pnl": str(sum((p.realized_pnl for p in self.positions.values()), ZERO)),
            "unrealized_pnl": str(
                equity - self.cash - sum(
                    (p.quantity * p.average_entry for p in self.positions.values()), ZERO
                )
            ),
            "fills": len(self.fills),
        }
