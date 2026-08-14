from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class Action:
    action_type: str
    target: str
    description: str
    mode: str = "dry_run"
    impact: str = "unknown"
    rollback_plan: str = ""
    approval_required: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
