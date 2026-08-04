from dataclasses import dataclass

from .infra import InfraResult
from .sre import SREResult


@dataclass
class SecurityResult:
    checks: list[str]
    approved_for_apply: bool


class SecurityAgent:
    def run(self, infra: InfraResult, sre: SREResult) -> SecurityResult:
        checks = [
            "terraform fmt -check",
            "terraform validate",
            "terraform plan sem apply",
            "revisao humana obrigatoria",
        ]
        checks.extend(sre.reliability_checks)
        checks.extend(sre.operational_policies)
        return SecurityResult(checks=checks, approved_for_apply=False)
