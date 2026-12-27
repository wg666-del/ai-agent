from app.ai_performance.schemas import (
    OptimizationDecision,
    PromptOptimizeResult,
)
from app.ai_performance.token_budget import token_estimator


class PromptOptimizer:
    def optimize_system_prompt(
        self,
        prompt: str,
    ) -> PromptOptimizeResult:
        original_tokens = token_estimator.estimate(prompt)
        notes: list[str] = []

        optimized = prompt

        duplicate_phrases = [
            "请严格遵守以上规则。",
            "不要输出无关内容。",
            "请保持专业。",
        ]

        for phrase in duplicate_phrases:
            count = optimized.count(phrase)
            if count > 1:
                optimized = optimized.replace(phrase, "", count - 1)
                notes.append(f"删除重复规则：{phrase}")

        replacements = {
            "你是一个非常专业、非常严谨、非常擅长企业级业务分析的人工智能助手": "你是企业级 AI 助手",
            "请你在回答问题的时候一定要注意": "注意",
            "如果用户提出的问题涉及到": "若涉及",
            "请不要输出任何和问题无关的内容": "不要输出无关内容",
        }

        for old, new in replacements.items():
            if old in optimized:
                optimized = optimized.replace(old, new)
                notes.append(f"压缩表达：{old} -> {new}")

        lines = [
            line.strip()
            for line in optimized.splitlines()
            if line.strip()
        ]

        optimized = "\n".join(lines)

        optimized_tokens = token_estimator.estimate(optimized)
        saved = max(0, original_tokens - optimized_tokens)

        decision = (
            OptimizationDecision.COMPRESS
            if saved > 0
            else OptimizationDecision.KEEP
        )

        return PromptOptimizeResult(
            original_prompt=prompt,
            optimized_prompt=optimized,
            original_tokens=original_tokens,
            optimized_tokens=optimized_tokens,
            saved_tokens=saved,
            decision=decision,
            notes=notes,
        )


prompt_optimizer = PromptOptimizer()