from dataclasses import dataclass
from pathlib import Path

from .architect import ArchitectResult
from .build import BuildResult
from .planner import PlanResult


@dataclass
class InfraResult:
    terraform_path: str
    notes: list[str]


class InfrastructureAgent:
    def run(
        self,
        plan: PlanResult,
        architecture: ArchitectResult,
        build: BuildResult,
        output_dir: Path,
    ) -> InfraResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        plan_file = output_dir / "infra_plan.txt"
        plan_file.write_text(
            "\n".join(
                [
                    plan.summary,
                    "",
                    "Servicos sugeridos:",
                    *[f"- {service}" for service in architecture.services],
                    "",
                    "Modelo de rede:",
                    f"- {architecture.network_model}",
                    "",
                    "Container image:",
                    f"- {build.registry}/{build.image_name}:{build.image_tag}",
                    "",
                    "Portas:",
                    *[
                        f"- {port_name}: {port_value}"
                        for port_name, port_value in architecture.ports.items()
                    ],
                    "",
                    "Restricoes:",
                    *[f"- {constraint}" for constraint in plan.constraints],
                ]
            ),
            encoding="utf-8",
        )

        notes = [
            "Arquivos Terraform ficam em ./terraform",
            "Esta demo gera apenas plano e validacao",
        ]
        return InfraResult(terraform_path="terraform", notes=notes)
