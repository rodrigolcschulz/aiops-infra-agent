import re
from pathlib import Path


class RunbookStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def get(self, service_name: str) -> str:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", service_name):
            raise ValueError("Nome de servico invalido para consulta de runbook.")

        path = self.root / f"runbook_{service_name}.md"
        try:
            return path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return ""
