"""
Langflow custom component: Requirements Parser.

Parses requirements from various formats (plain text, numbered list,
markdown checklist) into a normalised numbered list.
"""

import re

try:
    from lfx.custom.custom_component.component import Component
    from lfx.io import MultilineInput, Output
    from lfx.schema import Data, Message
except ImportError:
    from langflow.custom import Component
    from langflow.io import MultilineInput, Output
    from langflow.schema import Data
    from langflow.schema.message import Message


class RequirementsParser(Component):
    display_name = "Requirements Parser"
    description = (
        "Парсит требования из произвольного текста (нумерованный список, "
        "маркдаун-чеклист, простой текст) в нормализованный нумерованный список."
    )
    icon = "list"
    name = "RequirementsParser"

    inputs = [
        MultilineInput(
            name="raw_requirements",
            display_name="Raw Requirements",
            info="Требования в любом текстовом формате.",
            required=True,
        ),
    ]

    outputs = [
        Output(display_name="Parsed Requirements", name="parsed", method="parse"),
        Output(display_name="Requirements Data", name="data", method="parse_data"),
    ]

    @staticmethod
    def _clean_line(line: str) -> str:
        line = line.strip()
        line = re.sub(r"^[-*]\s*\[[ xX]?\]\s*", "", line)
        line = re.sub(r"^\d+[\.\)\-]\s*", "", line)
        line = re.sub(r"^[-*]\s+", "", line)
        return line.strip()

    def parse(self) -> Message:
        lines = (self.raw_requirements or "").strip().splitlines()
        requirements: list[str] = []
        for line in lines:
            cleaned = self._clean_line(line)
            if cleaned:
                requirements.append(cleaned)

        if not requirements:
            return Message(text="No requirements found in the input.")

        numbered = "\n".join(f"{i}. {req}" for i, req in enumerate(requirements, 1))
        self.status = f"Parsed {len(requirements)} requirement(s)"
        return Message(text=numbered)

    def parse_data(self) -> Data:
        lines = (self.raw_requirements or "").strip().splitlines()
        requirements: list[str] = []
        for line in lines:
            cleaned = self._clean_line(line)
            if cleaned:
                requirements.append(cleaned)

        return Data(data={"requirements": requirements, "count": len(requirements)})
