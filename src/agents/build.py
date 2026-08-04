from dataclasses import dataclass

from .planner import PlanResult


@dataclass
class BuildResult:
    image_name: str
    image_tag: str
    registry: str


class BuildAgent:
    def run(self, plan: PlanResult) -> BuildResult:
        return BuildResult(
            image_name="demo-app",
            image_tag="v0.1.0",
            registry="nexus.local:8082",
        )
