"""Platform connector contract. No connector here can place live orders."""
from __future__ import annotations
from abc import ABC, abstractmethod
from central.models import ConnectorCapabilities, ConnectorStatus, Instrument, MarketDataSnapshot, OrderIntent

class PlatformConnector(ABC):
    @property
    @abstractmethod
    def capabilities(self) -> ConnectorCapabilities: raise NotImplementedError
    @property
    @abstractmethod
    def status(self) -> ConnectorStatus: raise NotImplementedError
    @abstractmethod
    def fetch_market_data(self, instrument: Instrument) -> MarketDataSnapshot: raise NotImplementedError
    def validate_order(self, intent: OrderIntent) -> None:
        if intent.venue != self.capabilities.venue: raise ValueError("order venue does not match connector")
        if intent.instrument.market_type not in self.capabilities.supported_markets: raise ValueError("market type is not supported")
        if not self.capabilities.live_execution: raise RuntimeError("live execution is not enabled for this connector")
    def submit_order(self, intent: OrderIntent) -> dict:
        self.validate_order(intent)
        raise NotImplementedError("live order submission requires a separately reviewed connector")

class ConnectorRegistry:
    def __init__(self) -> None: self._connectors: dict[str, PlatformConnector] = {}
    def register(self, connector: PlatformConnector) -> None:
        venue = connector.capabilities.venue.strip().lower()
        if not venue: raise ValueError("connector venue is required")
        if venue in self._connectors: raise ValueError(f"connector already registered: {venue}")
        self._connectors[venue] = connector
    def get(self, venue: str) -> PlatformConnector:
        try: return self._connectors[venue.strip().lower()]
        except KeyError as exc: raise KeyError(f"connector not registered: {venue}") from exc
    def list_status(self) -> list[dict[str, str]]:
        return [{"venue": key, "status": item.status.value} for key, item in sorted(self._connectors.items())]
