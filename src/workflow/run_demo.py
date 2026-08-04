from pathlib import Path

from src.agents.architect import ArchitectAgent
from src.agents.build import BuildAgent
from src.agents.infra import InfrastructureAgent
from src.agents.planner import PlannerAgent
from src.agents.sre import SREAgent
from src.agents.security import SecurityAgent


def run(user_request: str) -> None:
    planner = PlannerAgent()
    architect = ArchitectAgent()
    build = BuildAgent()
    sre = SREAgent()
    infra = InfrastructureAgent()
    security = SecurityAgent()

    plan = planner.run(user_request)
    architecture = architect.run(plan)
    image = build.run(plan)
    sre_result = sre.run(architecture, image)
    infra_result = infra.run(plan, architecture, image, Path("generated"))
    security_result = security.run(infra_result, sre_result)

    print("=== Demo AIOps Infra Agent ===")
    print(f"Resumo: {plan.summary}")
    print("Servicos:", ", ".join(architecture.services))
    print("Imagem:", f"{image.registry}/{image.image_name}:{image.image_tag}")
    print("Portas:", ", ".join([f"{k}={v}" for k, v in architecture.ports.items()]))
    print("\nOwnership por papel:")
    for role_name, role_desc in plan.role_ownership.items():
        print(f"- {role_name}: {role_desc}")
    print("\nChecks de seguranca:")
    for check in security_result.checks:
        print(f"- {check}")

    print("\nAprovado para apply automatico?", security_result.approved_for_apply)
    print("Arquivo de plano salvo em: generated/infra_plan.txt")


if __name__ == "__main__":
    default_request = "Deploy de app web em AWS sem custo para demo"
    run(default_request)
