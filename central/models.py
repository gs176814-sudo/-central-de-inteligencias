"""Shared, platform-neutral trading domain models. They do not place orders."""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any

class MarketType(str, Enum):
    SPOT = "spot"
    MARGIN = "margin"
    FUTURES = "futures"
    VANILLA_OPTIONS = "vanilla_options"
    DIGITAL_OPTIONS = "digital_options"
    FOREX = "forex"
    CFD = "cfd"
    UNKNOWN = "unknown"

class ExecutionMode(str, Enum):
    MANUAL = "manual"
    APPROVAL_REQUIRED = "approval_required"
    PAPER = "paper"

class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"

class ConnectorStatus(str, Enum):
    NOT_CONFIGURED = "not_configured"
    AVAILABLE = "available"
    READ_ONLY = "read_only"
    PAPER_ONLY = "paper_only"
    DISABLED = "disabled"
    ERROR = "error"

@dataclass(frozen=True)
class Instrument:
    symbol: str
    market_type: MarketType
    venue: str
    quote_currency: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self) -> None:
        if not self.symbol.strip() or not self.venue.strip():
            raise ValueError("symbol and venue are required")

@dataclass(frozen=True)
class OrderIntent:
    """A proposed order. It is not an instruction to execute automatically."""
    venue: str
    instrument: Instrument
    side: OrderSide
    quantity: Decimal
    order_type: str = "market"
    limit_price: Decimal | None = None
    strategy_id: str | None = None
    rationale: str = ""
    risk_snapshot: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        if self.venue != self.instrument.venue:
            raise ValueError("order venue must match instrument venue")
        if self.order_type.lower() == "limit" and (self.limit_price is None or self.limit_price <= 0):
            raise ValueError("limit orders require a positive limit_price")
    def canonical_payload(self) -> dict[str, Any]:
        return {"venue": self.venue, "symbol": self.instrument.symbol,
                "market_type": self.instrument.market_type.value, "side": self.side.value,
                "quantity": str(self.quantity), "order_type": self.order_type.lower(),
                "limit_price": str(self.limit_price) if self.limit_price is not None else None,
                "strategy_id": self.strategy_id, "rationale": self.rationale,
                "risk_snapshot": self.risk_snapshot}

@dataclass(frozen=True)
class ConnectorCapabilities:
    venue: str
    supported_markets: tuple[MarketType, ...] = ()
    read_market_data: bool = False
    paper_execution: bool = False
    live_execution: bool = False
    official_api: bool = False
    notes: str = ""

@dataclass(frozen=True)
class MarketDataSnapshot:
    venue: str
    symbol: str
    observed_at: datetime
    source: str
    values: dict[str, Any]
    def __post_init__(self) -> None:
        if self.observed_at.tzinfo is None:
            raise ValueError("observed_at must be timezone-aware")
        if not self.source.strip():
            raise ValueError("market data source must be identified")
    @classmethod
    def now(cls, venue: str, symbol: str, source: str, values: dict[str, Any]) -> "MarketDataSnapshot":
        return cls(venue, symbol, datetime.now(timezone.utc), source, values)
