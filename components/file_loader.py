"""
Langflow custom component: Source File Loader.

Reads source files from a directory or explicit file paths
and concatenates them into a single text block for analysis.
"""

import os
from pathlib import Path

try:
    from lfx.custom.custom_component.component import Component
    from lfx.io import StrInput, MultilineInput, Output
    from lfx.schema import Message
except ImportError:
    from langflow.custom import Component
    from langflow.io import StrInput, MultilineInput, Output
    from langflow.schema.message import Message


class SourceFileLoader(Component):
    display_name = "Source File Loader"
    description = (
        "Загружает файлы исходного кода из директории или списка путей "
        "и объединяет их в один текстовый блок."
    )
    icon = "folder-open"
    name = "SourceFileLoader"

    BINARY_EXTENSIONS = {
        ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg",
        ".woff", ".woff2", ".ttf", ".eot",
        ".zip", ".tar", ".gz", ".bz2",
        ".exe", ".dll", ".so", ".dylib",
        ".pyc", ".pyo", ".class",
    }

    inputs = [
        StrInput(
            name="directory",
            display_name="Directory Path",
            info="Корневая директория для сканирования.",
            required=False,
            value="",
        ),
        MultilineInput(
            name="file_paths",
            display_name="File Paths",
            info="Явный список путей к файлам (по одному на строку). Приоритет над директорией.",
            required=False,
            value="",
        ),
        StrInput(
            name="extensions",
            display_name="File Extensions",
            info="Расширения через запятую, например .py,.js,.ts",
            value=".py,.js,.ts,.java,.go,.rs,.cpp,.c,.h,.cs",
        ),
        StrInput(
            name="max_file_size_kb",
            display_name="Max File Size (KB)",
            info="Пропускать файлы больше указанного размера (КБ).",
            value="500",
        ),
    ]

    outputs = [
        Output(display_name="Combined Source", name="source_text", method="load"),
    ]

    def load(self) -> Message:
        max_kb = int(self.max_file_size_kb or 500)
        allowed_ext = {
            e.strip() if e.strip().startswith(".") else f".{e.strip()}"
            for e in (self.extensions or "").split(",")
            if e.strip()
        }

        paths: list[Path] = []

        if self.file_paths and self.file_paths.strip():
            for line in self.file_paths.strip().splitlines():
                p = Path(line.strip())
                if p.is_file():
                    paths.append(p)
        elif self.directory and self.directory.strip():
            root = Path(self.directory.strip())
            if root.is_dir():
                for dirpath, _, filenames in os.walk(root):
                    for fname in sorted(filenames):
                        fp = Path(dirpath) / fname
                        if (
                            fp.suffix.lower() in allowed_ext
                            and fp.suffix.lower() not in self.BINARY_EXTENSIONS
                        ):
                            paths.append(fp)

        if not paths:
            return Message(text="No source files found.")

        parts: list[str] = []
        for fp in paths:
            if fp.stat().st_size > max_kb * 1024:
                parts.append(f"# --- {fp} [SKIPPED: exceeds {max_kb} KB] ---")
                continue
            try:
                content = fp.read_text(encoding="utf-8", errors="replace")
            except Exception as exc:
                parts.append(f"# --- {fp} [ERROR: {exc}] ---")
                continue
            parts.append(f"# === FILE: {fp} ===\n{content}")

        combined = "\n\n".join(parts)
        self.status = f"Loaded {len(parts)} file(s)"
        return Message(text=combined)
