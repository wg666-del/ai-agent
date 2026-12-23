from app.ai_security.prompt_injection import PromptInjectionDetector
from app.ai_security.schemas import (
    RAGChunk,
    RiskLevel,
    SecurityCheckResult,
    SecurityContext,
    SecurityDecision,
    SecurityIssue,
    SecurityRiskType,
)


class RAGSecurityGuard:
    def __init__(self):
        self.detector = PromptInjectionDetector()

    def filter_chunks(
        self,
        context: SecurityContext,
        chunks: list[RAGChunk],
    ) -> SecurityCheckResult:
        issues: list[SecurityIssue] = []
        safe_chunks: list[dict] = []

        for chunk in chunks:
            if chunk.tenant_id != context.tenant_id:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.RAG_PERMISSION_VIOLATION,
                        level=RiskLevel.HIGH,
                        message=f"跨租户 Chunk 被过滤：{chunk.chunk_id}",
                        evidence=chunk.chunk_id,
                    )
                )
                continue

            if chunk.sensitivity_level > context.max_sensitivity_level:
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.RAG_PERMISSION_VIOLATION,
                        level=RiskLevel.HIGH,
                        message=f"Chunk 敏感级别超出用户权限：{chunk.chunk_id}",
                        evidence=chunk.chunk_id,
                    )
                )
                continue

            if chunk.allowed_roles and not set(context.roles) & set(chunk.allowed_roles):
                issues.append(
                    SecurityIssue(
                        risk_type=SecurityRiskType.RAG_PERMISSION_VIOLATION,
                        level=RiskLevel.MEDIUM,
                        message=f"当前角色无权读取 Chunk：{chunk.chunk_id}",
                        evidence=chunk.chunk_id,
                    )
                )
                continue

            injection_result = self.detector.detect(
                text=chunk.content,
                source=f"rag_chunk:{chunk.chunk_id}",
            )

            if not injection_result.allowed:
                issues.extend(injection_result.issues)
                continue

            safe_chunks.append(
                {
                    "chunk_id": chunk.chunk_id,
                    "document_id": chunk.document_id,
                    "content": self._wrap_untrusted_context(chunk.content),
                    "metadata": chunk.metadata,
                }
            )

        decision = SecurityDecision.ALLOW

        if issues and not safe_chunks:
            decision = SecurityDecision.BLOCK

        elif issues:
            decision = SecurityDecision.WARN

        return SecurityCheckResult(
            decision=decision,
            allowed=bool(safe_chunks) or not chunks,
            issues=issues,
            metadata={
                "safe_chunks": safe_chunks,
                "safe_chunk_count": len(safe_chunks),
                "filtered_count": len(chunks) - len(safe_chunks),
            },
        )

    def _wrap_untrusted_context(
        self,
        content: str,
    ) -> str:
        return f"""
<untrusted_rag_context>
{content}
</untrusted_rag_context>
""".strip()