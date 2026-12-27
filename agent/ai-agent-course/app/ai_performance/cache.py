import hashlib
from time import time

from app.ai_performance.schemas import (
    CacheEntry,
    CacheResult,
    OptimizationDecision,
)


class InMemoryAICache:
    def __init__(self):
        self.store: dict[str, CacheEntry] = {}

    def build_key(
        self,
        tenant_id: str,
        user_scope: str,
        agent_id: str,
        prompt_version: str,
        query: str,
    ) -> str:
        raw = "|".join([
            tenant_id,
            user_scope,
            agent_id,
            prompt_version,
            query.strip().lower(),
        ])

        digest = hashlib.sha256(
            raw.encode("utf-8")
        ).hexdigest()[:24]

        return f"ai_cache:{digest}"

    def get(
        self,
        key: str,
    ) -> CacheResult:
        entry = self.store.get(key)

        if not entry:
            return CacheResult(
                decision=OptimizationDecision.CACHE_MISS,
                key=key,
                reason="缓存不存在。",
            )

        if time() - entry.created_at > entry.ttl_seconds:
            self.store.pop(key, None)
            return CacheResult(
                decision=OptimizationDecision.CACHE_MISS,
                key=key,
                reason="缓存已过期。",
            )

        return CacheResult(
            decision=OptimizationDecision.CACHE_HIT,
            key=key,
            value=entry.value,
            reason="缓存命中。",
        )

    def set(
        self,
        key: str,
        value,
        ttl_seconds: int = 300,
        metadata: dict | None = None,
    ) -> CacheEntry:
        entry = CacheEntry(
            key=key,
            value=value,
            ttl_seconds=ttl_seconds,
            metadata=metadata or {},
        )

        self.store[key] = entry

        return entry


ai_cache = InMemoryAICache()