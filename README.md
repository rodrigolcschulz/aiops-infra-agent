# AI Infrastructure & Operations Agent

> AI-driven infrastructure automation using local LLMs, multi-agent orchestration, Infrastructure as Code, Kubernetes and AWS.

An experimental **AI Operations platform** designed to assist with provisioning, validating, deploying and monitoring cloud infrastructure through natural language.

The system uses **local LLMs with Ollama**, multi-agent orchestration with **CrewAI**, Infrastructure as Code with **Terraform**, Kubernetes manifests, and an approval-based execution workflow.

The main goal is to explore how AI Agents can be safely integrated into **DevOps, Cloud Engineering and Infrastructure Operations**.

## Blueprint de evolucao

O planejamento para evoluir este demo para um Nexus AIOps com LLM local esta documentado em [docs/blueprint.md](docs/blueprint.md).

O blueprint organiza os objetivos de SRE, AIOps, observabilidade e cloud, define os contratos de evidencias, incidentes e acoes, e estabelece um roadmap com guardrails e criterios de aceite. Os arquivos em `labs/` sao usados como referencia de casos de uso, nao como dependencias de runtime.

O proximo incremento planejado e a Fase 0: adaptador Ollama, schemas estruturados e auditoria de execucao, sem chamadas cloud ou alteracoes no cluster.

---

## MVP Demo (No-Cost)

This repository now includes a **plan-only** demo flow to avoid AWS cost.

What this demo does:

* Runs a simple agent workflow (Planner, Infra, Security)
* Uses role-based specialists: Architect, Build and SRE
* Generates a plan artifact at `generated/infra_plan.txt`
* Validates Terraform and runs `terraform plan`
* **Does not run `terraform apply`**

Role model in this MVP:

* Architect: defines infrastructure topology, services and ports
* Build: defines container image name, tag and registry target
* SRE: enforces reliability checks and operational guardrails

Run workflow demo:

```powershell
python -m src.workflow.run_demo
```

Run Terraform no-cost checks:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\demo-plan.ps1
```

Do I need AWS account credentials now?

* For this MVP no-cost demo: **No**
* The flow is plan-only and does not execute apply
* Example variables are in `.env.example` only for future real execution

When you move to real AWS execution later:

* Copy `.env.example` to `.env`
* Fill `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
* Keep `ENABLE_RESOURCES=false` until explicit approval
* Never commit `.env` to git

Run Nexus local (optional for artifact demo):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\nexus-up.ps1
```

Stop Nexus local:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\nexus-down.ps1
```

Subir observabilidade local sem AWS:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\observability-up.ps1
```

Rodar a demo diretamente com Docker Compose:

```powershell
docker compose -f .\docker-compose.observability.yml build
docker compose -f .\docker-compose.observability.yml up -d
docker compose -f .\docker-compose.observability.yml ps
```

O `build` constroi a imagem local de `demo-app`. Na primeira subida, o Docker tambem baixa as imagens da stack de observabilidade. Para acompanhar os logs:

```powershell
docker compose -f .\docker-compose.observability.yml logs -f demo-app
```

Gerar trafego para a demo:

```powershell
Invoke-WebRequest http://localhost:8000/health
Invoke-WebRequest http://localhost:8000/
Invoke-WebRequest http://localhost:8000/fail -SkipHttpErrorCheck
Invoke-WebRequest http://localhost:8000/slow
```

O endpoint de metricas pode ser verificado diretamente:

```powershell
Invoke-WebRequest http://localhost:8000/metrics
```

Parar os containers sem remover volumes:

```powershell
docker compose -f .\docker-compose.observability.yml down
```

Remover tambem os volumes locais da demo:

```powershell
docker compose -f .\docker-compose.observability.yml down -v
```

Servicos locais:

* Demo app: `http://localhost:8000`
* Grafana: `http://localhost:3000` (`admin` / `admin` apenas para demo)
* Prometheus: `http://localhost:9090`
* Loki: `http://localhost:3100`
* Jaeger: `http://localhost:16686`

Parar observabilidade local:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\observability-down.ps1
```

Essa stack coleta metricas do Prometheus e cAdvisor, logs dos containers via Promtail/Loki e deixa Jaeger pronto para traces OTLP. Ela nao cria recursos AWS.

Roteiro rapido da demo MVP:

```powershell
Invoke-WebRequest http://localhost:8000/health
Invoke-WebRequest http://localhost:8000/
Invoke-WebRequest http://localhost:8000/fail -SkipHttpErrorCheck
Invoke-WebRequest http://localhost:8000/slow
Invoke-WebRequest http://localhost:8000/metrics
```

Depois, consulte `demo_http_requests_total` no Prometheus ou abra o datasource Prometheus no Grafana. Os logs JSON da aplicacao ficam disponiveis no datasource Loki.

---

## Kubernetes and Nexus Status

Current implementation:

* Kubernetes manifests are available in `kubernetes/`
* Namespace, Deployment, Service and HPA are included
* Nexus is available via `docker-compose.nexus.yml` for local artifact repository demo

Kubernetes files:

```text
kubernetes/
├── namespace.yaml
├── deployment.yaml
├── service.yaml
└── hpa.yaml
```

---

## What IaC Means Here

In this project, **Infrastructure as Code (IaC)** means that infrastructure is defined in versioned files instead of manual clicks in AWS Console.

For this MVP:

* Terraform files under `terraform/` describe desired AWS resources
* Agent output proposes IaC changes instead of directly calling AWS APIs
* Validation happens before any deployment action (`fmt`, `validate`, `plan`)
* Human approval is required before enabling any real apply step

This keeps the flow reproducible, reviewable and safer for AI-assisted operations.

---

## Architecture

```text
                         ┌──────────────────────┐
                         │       User           │
                         │ Natural Language     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    Local LLM         │
                         │      Ollama          │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │      CrewAI          │
                         │  Agent Orchestration │
                         └──────────┬───────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
       ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
       │   Planner   │       │    Infra    │       │   Security  │
       │    Agent    │       │    Agent    │       │    Agent    │
       └──────┬──────┘       └──────┬──────┘       └──────┬──────┘
              │                     │                     │
              └─────────────────────┼─────────────────────┘
                                    ▼
                         ┌──────────────────────┐
                         │   Infrastructure     │
                         │      as Code         │
                         │                      │
                         │ Terraform + K8s      │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │    Validation        │
                         │                      │
                         │ terraform validate   │
                         │ terraform plan       │
                         │ security scanning     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   Human Approval     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │         AWS          │
                         │                      │
                         │   EKS / Services     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   Observability      │
                         │                      │
                         │ Prometheus           │
                         │ Grafana               │
                         │ Loki                  │
                         └──────────────────────┘
```

---

## Example

A user can describe an infrastructure requirement using natural language:

```text
Deploy a FastAPI application to AWS with Kubernetes,
PostgreSQL and horizontal autoscaling.
```

The AI system analyzes the request and creates an infrastructure plan.

```text
User Request
     │
     ▼
Planner Agent
     │
     ├── Infrastructure requirements
     ├── Application requirements
     └── Security requirements
             │
             ▼
        Infrastructure Agent
             │
             ├── Terraform
             └── Kubernetes manifests
                     │
                     ▼
               Security Agent
                     │
                     ├── IaC validation
                     └── Security checks
                             │
                             ▼
                       Terraform Plan
                             │
                             ▼
                       Human Approval
                             │
                             ▼
                         AWS Deploy
```

The agent does **not automatically execute infrastructure changes without validation and approval**.

---

# Agents

## Planner Agent

Responsible for interpreting the user's request and creating an infrastructure plan.

Responsibilities:

* Understand infrastructure requirements
* Identify required AWS services
* Determine application dependencies
* Define deployment strategy
* Delegate tasks to specialized agents

---

## Infrastructure Agent

Responsible for generating Infrastructure as Code.

Responsibilities:

* Generate Terraform modules
* Create Kubernetes manifests
* Configure networking
* Define compute resources
* Configure storage
* Configure application deployment

Example output:

```text
terraform/
├── main.tf
├── variables.tf
├── outputs.tf
├── providers.tf
└── modules/
    ├── network/
    ├── eks/
    └── database/

kubernetes/
├── deployment.yaml
├── service.yaml
├── configmap.yaml
├── hpa.yaml
└── ingress.yaml
```

---

## Security Agent

Reviews the infrastructure generated by the other agents.

Responsibilities:

* Detect insecure configurations
* Validate Terraform
* Scan IaC
* Check Kubernetes configuration
* Identify exposed secrets
* Recommend security improvements

Potential tooling:

```text
Terraform Validate
Terraform Plan
Checkov
tfsec
Kubernetes validation
```

---

## Operations Agent

Responsible for infrastructure health and operational analysis.

It can consume:

* Application logs
* Kubernetes events
* Metrics
* Resource utilization
* Deployment status

Example:

```text
CPU utilization increased above threshold.

Analysis:
- Pod replica count is insufficient.
- HPA configuration is missing.
- Application is receiving increased traffic.

Recommendation:
Increase minimum replicas from 2 to 4.
```

The agent can then propose an IaC change rather than directly modifying production infrastructure.

---

# Infrastructure as Code

The project follows an **IaC-first approach**.

AI Agents do not directly construct infrastructure through arbitrary cloud API calls.

Instead, they generate and modify declarative configuration.

```text
Natural Language
       │
       ▼
     Agent
       │
       ▼
Terraform / Kubernetes
       │
       ▼
Validation
       │
       ▼
Terraform Plan
       │
       ▼
Approval
       │
       ▼
Apply
```

This provides:

* Reproducibility
* Version control
* Reviewability
* Auditability
* Rollback capability
* Safer AI-driven automation

---

# Observability

The platform is designed around the idea that AI-driven infrastructure needs **observability at both the infrastructure and agent levels**.

### Infrastructure

```text
Kubernetes
    │
    ├── Metrics
    │      └── Prometheus
    │
    ├── Dashboards
    │      └── Grafana
    │
    └── Logs
           └── Loki
```

### AI Agent

The system can also track:

* Agent execution time
* LLM latency
* Token consumption
* Tool calls
* Failed tool calls
* Agent handoffs
* Generated infrastructure
* Validation failures
* Approval/rejection events

Example:

```text
Agent Run
├── Planner
│   └── 1.8s
│
├── Infrastructure Agent
│   ├── Terraform generation
│   └── Kubernetes generation
│
├── Security Agent
│   ├── Checkov
│   └── terraform validate
│
└── Approval
    └── Approved
```

---

# Human-in-the-Loop

Infrastructure automation can have destructive consequences.

For that reason, the project separates:

```text
Planning
   ↓
Generation
   ↓
Validation
   ↓
Plan
   ↓
Approval
   ↓
Execution
```

The AI can propose changes, but execution can require explicit human approval.

Example:

```text
⚠ Infrastructure changes detected

Resources to be created:
+ EKS Cluster
+ VPC
+ RDS PostgreSQL
+ Load Balancer

Estimated changes: 14

Terraform plan generated successfully.

Waiting for approval...
```

---

# Tech Stack

### AI

* Python
* Ollama
* Local LLMs
* CrewAI
* Prompt Engineering
* Tool Calling
* Agent Orchestration

### Cloud

* AWS
* EKS
* EC2
* RDS
* S3
* IAM
* VPC

### Infrastructure

* Terraform
* Kubernetes
* Docker
* Kubernetes Manifests

### Observability

* Prometheus
* Grafana
* Loki
* OpenTelemetry

### Security

* Checkov
* tfsec
* IAM policies
* Kubernetes security validation

### Development

* FastAPI
* Git
* GitHub Actions
* Pytest

---

# Project Structure

```text
aiops-infrastructure-agent/
│
├── agents/
│   ├── planner.py
│   ├── infrastructure.py
│   ├── security.py
│   └── operations.py
│
├── tools/
│   ├── terraform.py
│   ├── kubernetes.py
│   ├── aws.py
│   └── monitoring.py
│
├── crews/
│   └── infrastructure_crew.py
│
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   └── modules/
│
├── kubernetes/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── ingress.yaml
│   └── hpa.yaml
│
├── monitoring/
│   ├── prometheus/
│   ├── grafana/
│   └── loki/
│
├── tests/
│
├── docker/
│
├── .github/
│   └── workflows/
│
├── main.py
├── requirements.txt
└── README.md
```

---

# Example Workflow

### 1. User request

```text
Create an environment to run a FastAPI API
with three replicas and autoscaling.
```

### 2. Planning

The Planner Agent determines:

```text
Application:
FastAPI

Runtime:
Container

Orchestration:
Kubernetes

Replicas:
3

Autoscaling:
Enabled

Cloud:
AWS EKS
```

### 3. IaC generation

The Infrastructure Agent creates:

```text
Terraform
+
Docker configuration
+
Kubernetes manifests
```

### 4. Security validation

The Security Agent checks:

```text
✓ Terraform syntax
✓ IAM configuration
✓ Kubernetes manifests
✓ Container configuration
✓ Secrets handling
```

### 5. Infrastructure plan

```text
terraform plan
```

### 6. Human approval

```text
Infrastructure plan ready.

Approve deployment? [y/N]
```

### 7. Deployment

After approval:

```text
terraform apply
kubectl apply
```

### 8. Monitoring

The Operations Agent monitors the environment and can identify operational problems.

---

# Goals

This project explores the use of **Generative AI and autonomous agents for Infrastructure Engineering**, with emphasis on:

* AI-assisted Infrastructure as Code
* Multi-agent systems
* Local LLM execution
* Cloud automation
* Kubernetes operations
* Infrastructure validation
* Security
* Observability
* Human-in-the-loop workflows
* Safe AI automation

---

# Roadmap

O roadmap abaixo reflete o estado executavel do repositorio. O detalhamento de arquitetura e criterios de aceite esta em [docs/blueprint.md](docs/blueprint.md).

## Fase 0 — Fundacao local

* [x] Estrutura Python e workflow de planejamento
* [x] Schemas de evidencia, incidente e acao
* [x] Adaptador configuravel para Ollama
* [x] Auditoria de execucoes em JSONL
* [x] Testes unitarios sem dependencia externa

## Fase 1 — SRE e observabilidade local

* [x] Manifests Kubernetes de exemplo
* [x] Ferramentas Kubernetes read-only
* [x] Consulta segura de runbooks
* [x] Cliente Prometheus read-only
* [x] Clientes Loki e Jaeger read-only
* [x] Diagnostico SRE com evidencias e acao `dry_run`
* [x] Compose local com Prometheus, Grafana, Loki, Promtail, Jaeger e cAdvisor
* [x] Aplicacao demo com metricas e logs de negocio
* [ ] Traces de negocio enviados ao Jaeger
* [ ] Correlacao temporal e deteccao de anomalias

## Fase 2 — AIOps assistido

* [ ] Traducao controlada de linguagem natural para PromQL e LogQL
* [ ] Alertas preditivos de saturacao
* [ ] Dashboards de incidente gerados pelo agente
* [ ] Priorizacao de hipoteses por evidencia e confianca
* [ ] Post-mortem estruturado

## Fase 3 — IaC e cloud

* [x] Terraform fmt, validate e plan sem apply
* [x] VPC e Security Group declarados em modo opt-in
* [ ] Provider AWS usando Profile/SSO ou cadeia padrao de credenciais
* [ ] Subnets, compute, load balancer e IAM
* [ ] EKS e RDS opcionais
* [ ] Consultas cloud read-only
* [ ] Proposta de diff ou PR antes de qualquer apply

## Fase 4 — Seguranca e operacao assistida

* [x] Guardrails de aprovacao humana no fluxo atual
* [x] Politica de nao executar apply automaticamente
* [x] Auditoria basica de eventos
* [ ] Checkov, Trivy e OPA integrados
* [ ] ChatOps ou API
* [ ] Fila de aprovacao com expiracao
* [ ] GitOps e rollback verificado
* [ ] Auto-remediacao limitada e explicitamente autorizada

---

# Design Principles

### AI proposes, Infrastructure as Code executes.

The AI Agent should not become an uncontrolled administrator.

Instead:

```text
AI
 ↓
Plan
 ↓
IaC
 ↓
Validation
 ↓
Review
 ↓
Execution
```

This makes AI-driven infrastructure automation more **reproducible, auditable and controllable**.

---

# Disclaimer

This repository is an experimental and educational project focused on AI Agents, Cloud Infrastructure and AIOps.

It should not be used to provision production infrastructure without appropriate security reviews, access controls, testing and operational safeguards.

---

## Author

**Rodrigo Lacerda Carvalho Schulz**

AI Engineer / Data Engineer

Interests:

`AI Agents` · `LLMs` · `RAG` · `MCP` · `Cloud` · `Data Engineering` · `MLOps` · `AIOps`
