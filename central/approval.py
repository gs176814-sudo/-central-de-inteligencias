"""Exact-scope approval gate. In-memory only; not production authorization."""
from __future__ import annotations
import hashlib, json, secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from central.models import OrderIntent

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CONSUMED = "consumed"
    EXPIRED = "expired"

@dataclass
class ApprovalRequest:
    request_id: str
    payload_hash: str
    payload: dict
    created_at: datetime
    expires_at: datetime
    status: ApprovalStatus = ApprovalStatus.PENDING
    decided_by: str | None = None
    decided_at: datetime | None = None

class ApprovalManager:
    """Approval binds to one immutable order payload and can be consumed once."""
    def __init__(self, ttl: timedelta = timedelta(minutes=10)) -> None:
        if ttl.total_seconds() <= 0: raise ValueError("approval TTL must be positive")
        self._ttl, self._requests = ttl, {}
    @staticmethod
    def _digest(payload: dict) -> str:
        return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()
    def request(self, intent: OrderIntent, now: datetime | None = None) -> ApprovalRequest:
        now = now or datetime.now(timezone.utc)
        if now.tzinfo is None: raise ValueError("now must be timezone-aware")
        payload = intent.canonical_payload()
        req = ApprovalRequest(secrets.token_urlsafe(18), self._digest(payload), payload, now, now + self._ttl)
        self._requests[req.request_id] = req
        return req
    def decide(self, request_id: str, *, approve: bool, actor: str, now: datetime | None = None) -> ApprovalRequest:
        now = now or datetime.now(timezone.utc)
        if now.tzinfo is None: raise ValueError("now must be timezone-aware")
        if not actor.strip(): raise ValueError("approver identity is required")
        req = self._get(request_id, now, (ApprovalStatus.PENDING,))
        req.status = ApprovalStatus.APPROVED if approve else ApprovalStatus.REJECTED
        req.decided_by, req.decided_at = actor, now
        return req
    def consume(self, request_id: str, intent: OrderIntent, now: datetime | None = None) -> dict:
        """Validate exact approved scope and consume once; never submits an order."""
        now = now or datetime.now(timezone.utc)
        req = self._get(request_id, now, (ApprovalStatus.APPROVED,))
        if self._digest(intent.canonical_payload()) != req.payload_hash:
            raise ValueError("approved scope differs from proposed order")
        req.status = ApprovalStatus.CONSUMED
        return dict(req.payload)
    def _get(self, request_id: str, now: datetime, allowed: tuple[ApprovalStatus, ...]) -> ApprovalRequest:
        req = self._requests.get(request_id)
        if req is None: raise KeyError("approval request not found")
        if req.status not in allowed: raise ValueError(f"request cannot proceed: {req.status.value}")
        if now >= req.expires_at:
            req.status = ApprovalStatus.EXPIRED
            raise ValueError("approval request expired")
        if self._digest(req.payload) != req.payload_hash: raise ValueError("approval payload integrity check failed")
        return req
