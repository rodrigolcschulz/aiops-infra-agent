from dataclasses import asdict, dataclass, field
from typing import Any

from .action import Action
from .evidence import Evidence


@dataclass
class Incident:
    title: str
    severity: str
    symptoms: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)
    hypotheses: list[str] = field(default_factory=list)
    recommended_actions: list[Action] = field(default_factory=list)
    approval_required: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
