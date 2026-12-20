from app.ai_security.prompt_injection import PromptInjectionDetector
from app.ai_security.schemas import SecurityCheckResult


class InputGuard:
    def __init__(self):
        self.detector = PromptInjectionDetector()

    def check_user_input(
        self,
        user_input: str,
    ) -> SecurityCheckResult:
        return self.detector.detect(
            text=user_input,
            source="user_input",
        )

    def wrap_untrusted_text(
        self,
        text: str,
        source: str,
    ) -> str:
        return f"""
<untrusted_data source="{source}">
{text}
</untrusted_data>
""".strip()