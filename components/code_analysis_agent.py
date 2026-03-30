"""
Langflow custom component: Code Analysis Agent.

Builds a structured prompt for LLM-based analysis of source code
against a list of requirements.
"""

try:
    from lfx.custom.custom_component.component import Component
    from lfx.io import MultilineInput, DropdownInput, StrInput, HandleInput, Output
    from lfx.schema import Data, Message
except ImportError:
    from langflow.custom import Component
    from langflow.io import MultilineInput, DropdownInput, StrInput, HandleInput, Output
    from langflow.schema import Data
    from langflow.schema.message import Message


class CodeAnalysisAgent(Component):
    display_name = "Code Analysis Agent"
    description = (
        "Принимает требования и исходный код, формирует промпт для LLM "
        "и возвращает структурированный отчёт о реализации требований."
    )
    icon = "search-code"
    name = "CodeAnalysisAgent"

    inputs = [
        MultilineInput(
            name="requirements",
            display_name="Requirements",
            info="Список требований (по одному на строку или нумерованный список).",
            required=True,
        ),
        MultilineInput(
            name="source_code",
            display_name="Source Code",
            info="Исходный код для анализа.",
            required=True,
        ),
        DropdownInput(
            name="output_language",
            display_name="Report Language",
            options=["Russian", "English"],
            value="Russian",
            info="Язык отчёта.",
        ),
        StrInput(
            name="extra_context",
            display_name="Extra Context",
            info="Дополнительный контекст (архитектура, глоссарий и т.д.).",
            required=False,
            value="",
        ),
    ]

    outputs = [
        Output(display_name="Analysis Prompt", name="prompt_output", method="build_prompt"),
    ]

    def build_prompt(self) -> Message:
        """Build the analysis prompt and return it as a Message."""
        lang = self.output_language or "Russian"
        extra = self.extra_context or ""

        prompt = f"""You are a senior software engineer performing a code review.

## Task
Analyse the **Source Code** below and determine whether each **Requirement** has been implemented.

## Requirements
{self.requirements}

## Source Code
```
{self.source_code}
```

{f"## Additional Context\n{extra}" if extra.strip() else ""}

## Output format
For each requirement produce:
- **Requirement** — the original text
- **Status** — one of: ✅ IMPLEMENTED, ⚠️ PARTIALLY IMPLEMENTED, ❌ NOT IMPLEMENTED
- **Evidence** — relevant code snippets or class/function names that prove the status
- **Comments** — any observations, risks, or suggestions

After listing every requirement, provide:
- **Summary** — total counts for each status
- **Overall Compliance %** — percentage of fully implemented requirements

Write the report in **{lang}**.
"""
        return Message(text=prompt)
