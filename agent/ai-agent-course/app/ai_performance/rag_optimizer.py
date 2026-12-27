from app.ai_performance.schemas import (
    RAGOptimizePlan,
    TaskComplexity,
)


class RAGOptimizer:
    def classify_complexity(
        self,
        user_input: str,
    ) -> TaskComplexity:
        if any(word in user_input for word in ["深度研究", "完整报告", "竞品分析", "多维度"]):
            return TaskComplexity.DEEP

        if any(word in user_input for word in ["分析", "方案", "总结", "对比"]):
            return TaskComplexity.COMPLEX

        if len(user_input) > 80:
            return TaskComplexity.NORMAL

        return TaskComplexity.SIMPLE

    def create_plan(
        self,
        query: str,
    ) -> RAGOptimizePlan:
        complexity = self.classify_complexity(query)
        notes: list[str] = []

        if complexity == TaskComplexity.SIMPLE:
            notes.append("简单问题：优先 exact match，减少 query rewrite 和 rerank。")
            return RAGOptimizePlan(
                query=query,
                need_query_rewrite=False,
                top_k=3,
                rerank_top_n=0,
                use_exact_match=True,
                use_cache=True,
                context_budget=1200,
                notes=notes,
            )

        if complexity == TaskComplexity.NORMAL:
            notes.append("普通问题：使用较小 top_k，必要时 rerank。")
            return RAGOptimizePlan(
                query=query,
                need_query_rewrite=False,
                top_k=5,
                rerank_top_n=5,
                use_exact_match=False,
                use_cache=True,
                context_budget=2500,
                notes=notes,
            )

        if complexity == TaskComplexity.COMPLEX:
            notes.append("复杂问题：启用 query rewrite 和 rerank。")
            return RAGOptimizePlan(
                query=query,
                need_query_rewrite=True,
                top_k=10,
                rerank_top_n=10,
                use_exact_match=False,
                use_cache=True,
                context_budget=5000,
                notes=notes,
            )

        notes.append("深度任务：允许更大 top_k，但建议异步执行。")
        return RAGOptimizePlan(
            query=query,
            need_query_rewrite=True,
            top_k=20,
            rerank_top_n=20,
            use_exact_match=False,
            use_cache=True,
            context_budget=8000,
            notes=notes,
        )


rag_optimizer = RAGOptimizer()