from dataclasses import dataclass

from .planner import PlanResult


@dataclass
class ArchitectResult:
    services: list[str]
    network_model: str
    ports: dict[str, int]


class ArchitectAgent:
    def run(self, plan: PlanResult) -> ArchitectResult:
        services = ["vpc", "security_group", "compute", "load_balancer"]
        ports = {
            "container": 80,
            "service": 80,
            "healthcheck": 8080,
        }
        return ArchitectResult(
            services=services,
            network_model="private-subnets + controlled ingress",
            ports=ports,
        )
