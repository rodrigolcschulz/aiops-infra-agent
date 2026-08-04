from dataclasses import dataclass


@dataclass
class PlanResult:
    summary: str
    services: list[str]
    constraints: list[str]
    role_ownership: dict[str, str]


class PlannerAgent:
    def run(self, user_request: str) -> PlanResult:
        summary = f"Plano para: {user_request.strip()}"
        services = ["vpc", "ec2", "security_group"]
        constraints = [
            "Sem apply automatico",
            "Validar Terraform antes de qualquer deploy",
            "Manter custo zero na demo",
        ]
        role_ownership = {
            "architect": "Define topologia de infra, rede e servicos",
            "build": "Define imagem de container e parametros de exposicao",
            "sre": "Valida confiabilidade, operacao e guardrails",
        }
        return PlanResult(
            summary=summary,
            services=services,
            constraints=constraints,
            role_ownership=role_ownership,
        )
