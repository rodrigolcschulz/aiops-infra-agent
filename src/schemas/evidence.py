from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class Evidence:
    source: str
    query: str
    subject: str
    data: Any
    observed_at: str

    @classmethod
    def now(
        cls,
        source: str,
        query: str,
        subject: str,
        data: Any,
    ) -> "Evidence":
        return cls(
            source=source,
            query=query,
            subject=subject,
            data=data,
            observed_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
