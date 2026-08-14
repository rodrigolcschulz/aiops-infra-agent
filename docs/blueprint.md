# Nexus AIOps Local LLM Blueprint

## 1. Objetivo

Evoluir o projeto de um demo de planejamento de infraestrutura para um Nexus AIOps capaz de apoiar operacoes SRE, observabilidade, cloud e resposta a incidentes usando LLM local.

O sistema deve analisar evidencias reais, propor mudancas reproduziveis e executar somente acoes autorizadas. O LLM orienta o raciocinio; ferramentas controladas fornecem dados e executam operacoes.

## 2. Escopo funcional

### SRE e operacoes

- Diagnosticar incidentes em Kubernetes.
- Correlacionar eventos, status de pods, logs, metricas e traces.
- Consultar runbooks oficiais.
- Gerar causa provavel, nivel de confianca e plano de remediacao.
- Produzir post-mortem apos o incidente.

### AIOps

- Traduzir perguntas operacionais para PromQL.
- Detectar anomalias de CPU, memoria, disco, erro e latencia.
- Projetar saturacao e risco de indisponibilidade.
- Recomendar alertas e dashboards.

### Observabilidade

- Consultar Prometheus para metricas.
- Consultar Loki ou fonte equivalente para logs.
- Consultar Jaeger ou OpenTelemetry para traces.
- Registrar evidencias, timestamps, consultas e resultados.
- Medir latencia do LLM, chamadas de ferramentas e falhas do agente.

### Cloud e IaC

- Consultar inventario cloud em modo read-only.
- Avaliar VPC, compute, Kubernetes, banco, IAM e custos.
- Gerar ou alterar Terraform e manifestos Kubernetes.
- Executar `terraform fmt`, `validate` e `plan` antes de qualquer apply.
- Manter GitOps e revisao humana como caminhos preferenciais.

## 3. Principios de projeto

1. **IA propoe; IaC executa.** O agente nao deve fazer chamadas arbitrarias a APIs cloud.
2. **Evidencia antes de conclusao.** Diagnosticos devem citar a fonte consultada e o horario da observacao.
3. **Read-only por padrao.** Ferramentas de escrita e execucao exigem uma aprovacao explicita.
4. **Acao reversivel primeiro.** Preferir dry-run, patch, rollback e PR a comandos destrutivos.
5. **Politica fora do prompt.** Guardrails devem ser codigo testavel, nao apenas instrucoes para o LLM.
6. **Local-first.** Ollama e os dados operacionais locais devem funcionar sem dependencia de um provedor de LLM externo.
7. **Auditoria completa.** Cada run registra solicitacao, evidencias, raciocinio resumido, ferramentas, proposta, aprovacao e resultado.

## 4. Arquitetura alvo

```text
Usuario / ChatOps / API
          |
          v
Orquestrador Nexus e registro de auditoria
          |
          v
LLM local via Ollama
          |
    +-----+------+--------+---------+---------+
    |            |        |         |         |
   SRE        AIOps    Observ.   Cloud    Security/FinOps
    |            |        |         |         |
 kubectl      PromQL   Prom/Loki Jaeger   Terraform/AWS
 runbooks      alertas  traces    cloud    scans/custos
    +------------+--------+---------+---------+
                         |
                         v
              Diagnostico e plano de acao
                         |
                         v
             Guardrails e aprovacao humana
                         |
                         v
                Execucao controlada / PR
```

## 5. Componentes planejados

```text
src/
├── agents/
│   ├── sre.py
│   ├── aiops.py
│   ├── observability.py
│   ├── cloud.py
│   ├── security.py
│   └── finops.py
├── tools/
│   ├── kubernetes.py
│   ├── prometheus.py
│   ├── logs.py
│   ├── traces.py
│   ├── aws.py
│   ├── terraform.py
│   └── runbooks.py
├── llm/
│   └── ollama.py
├── policies/
│   └── guardrails.py
├── schemas/
│   ├── incident.py
│   ├── evidence.py
│   └── action.py
└── workflow/
    └── run_demo.py
```

O projeto atual ja possui `PlannerAgent`, `ArchitectAgent`, `BuildAgent`, `InfrastructureAgent`, `SREAgent` e `SecurityAgent`. Esses componentes serao mantidos como base do fluxo IaC e evoluidos gradualmente, sem importar diretamente os modulos didaticos de `labs`.

## 6. Contratos essenciais

### Evidence

Toda observacao operacional deve carregar:

- `source`: ferramenta ou sistema de origem.
- `query`: consulta ou comando read-only utilizado.
- `observed_at`: horario da observacao.
- `subject`: servico, namespace, recurso ou incidente.
- `data`: resultado estruturado.

### Incident

Um incidente deve conter:

- `title` e `severity`.
- `symptoms` observados.
- `evidence` coletadas.
- `hypotheses` ordenadas por confianca.
- `recommended_actions`.
- `rollback_plan`.
- `approval_required`.

### Action

Toda acao proposta deve declarar:

- tipo e alvo.
- impacto estimado.
- comando ou alteracao declarativa.
- modo `dry_run`, `plan` ou `apply`.
- politica que permite ou bloqueia a execucao.
- aprovador e timestamp, quando aplicavel.

## 7. Fluxo operacional

```text
1. Receber solicitacao ou alerta
2. Classificar dominio e severidade
3. Coletar evidencias read-only
4. Correlacionar metricas, logs, traces e estado da infraestrutura
5. Consultar runbook e politicas
6. Gerar diagnostico estruturado
7. Propor acao reversivel e plano de rollback
8. Validar Terraform/Kubernetes e seguranca
9. Solicitar aprovacao quando houver escrita ou impacto
10. Executar somente a acao autorizada
11. Verificar resultado e registrar auditoria
```

## 8. Guardrails obrigatorios

- Bloquear `terraform apply` sem aprovacao explicita.
- Bloquear comandos destrutivos por padrao.
- Exigir `--dry-run` para operacoes Kubernetes suportadas.
- Nao expor secrets em prompts, logs ou respostas.
- Validar caminhos de arquivos antes de leitura e escrita.
- Restringir ferramentas por agente e por ambiente.
- Aplicar timeout, limite de saida e allowlist de comandos.
- Registrar rejeicoes e falhas de ferramentas.
- Diferenciar ambientes local, staging e producao.

## 9. Roadmap incremental

### Fase 0 - Fundacao observavel

- Criar schemas de `Evidence`, `Incident` e `Action`.
- Criar adaptador Ollama configuravel por ambiente.
- Adicionar registro de execucao, ferramenta, duracao e erro.
- Cobrir os contratos com testes unitarios.

**Aceite:** o workflow local gera uma resposta estruturada e uma trilha de auditoria sem chamar cloud.

### Fase 1 - SRE Kubernetes

- Implementar ferramentas read-only para pods, eventos, deployments e logs.
- Evoluir `SREAgent` para consumir evidencias reais.
- Adicionar consulta a runbooks locais.
- Gerar diagnostico e remediacao em modo dry-run.

**Aceite:** dado um pod com falha, o agente identifica evidencias, sugere correcao e nao altera o cluster.

### Fase 2 - Observabilidade e AIOps

- Integrar Prometheus, Loki e traces.
- Implementar tradutor controlado de linguagem natural para PromQL.
- Adicionar deteccao simples de tendencia e saturacao.
- Gerar relatorio de incidente com correlacao temporal.

**Aceite:** uma pergunta sobre latencia ou disco produz consulta validada, dados de origem e recomendacao explicavel.

### Fase 3 - IaC, seguranca e cloud

- Encapsular Terraform e validadores em ferramentas controladas.
- Adicionar Checkov, Trivy e OPA quando disponiveis.
- Implementar consultas cloud read-only.
- Gerar proposta de PR ou diff, nunca apply automatico.

**Aceite:** mudancas invalidas ou inseguras sao bloqueadas antes da aprovacao.

### Fase 4 - Operacao assistida

- Adicionar ChatOps ou API.
- Implementar fila de aprovacao e expiracao de propostas.
- Integrar GitOps.
- Adicionar FinOps e post-mortem automatico.

**Aceite:** uma operacao de escrita possui aprovacao, auditoria, rollback e verificacao pos-acao.

## 10. Referencia dos labs

Os labs funcionam como catalogo de casos de uso e testes de conceito:

- `modulo2`: IaC e compliance.
- `modulo3`: operacoes Kubernetes e canary.
- `modulo4`: troubleshooting com metricas, traces e self-healing.
- `modulo5`: PromQL, previsao e dashboards.
- `modulo6`: ChatOps.
- `modulo7`: DevSecOps.
- `modulo8`: CI/CD.
- `modulo9`: FinOps.
- `modulo10`: RAG com runbooks.
- `modulo11`: guardrails e human-in-the-loop.
- `modulo12`: coordenacao multidominio.

Eles sao referencia de comportamento, nao dependencias de runtime. Antes de reutilizar qualquer ferramenta, ela deve ser adaptada para retornar dados estruturados, aplicar limites e passar por testes.

## 11. Status e proximo incremento

A Fase 0 foi iniciada com:

- schemas estruturados em `src/schemas/` para evidencia, incidente e acao.
- adaptador configuravel para Ollama em `src/llm/ollama.py`.
- auditoria JSONL em `src/audit.py`.
- testes locais sem dependencia de Ollama, Kubernetes ou cloud.

A Fase 1 foi iniciada com:

- cliente Kubernetes read-only para status de pods, eventos e logs.
- consulta de runbooks locais com validacao do nome do servico.
- `SREAgent.diagnose()` produzindo incidente estruturado e acao `dry_run`.
- testes com executor `kubectl` simulado, sem necessidade de cluster real.
- cliente Prometheus read-only para consultas instantaneas.
- metricas Prometheus opcionais anexadas como evidencia do incidente.
- cliente Loki read-only para consultas LogQL.
- cliente Jaeger read-only para traces por servico e janela temporal.
- logs e traces opcionais anexados ao mesmo incidente estruturado.
- Compose local com Prometheus, Grafana, Loki, Promtail, Jaeger e cAdvisor.
- datasources do Grafana provisionados para a stack local.
- aplicacao demo local com endpoints de saude, falha controlada, latencia e metricas Prometheus.
- logs JSON da aplicacao coletados pelo Promtail/Loki.

O proximo incremento e enviar traces de negocio ao Jaeger e adicionar regras de correlacao temporal/anomalia, para transformar telemetria real de aplicacao em hipoteses priorizadas. Qualquer remediacao continua em `dry_run`.
