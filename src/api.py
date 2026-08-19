from fastapi import FastAPI
from pydantic import BaseModel

from src.agents.aiops import AIOpsAgent

app = FastAPI(title="AIOps Local API", version="0.1.0")


class DiagnoseRequest(BaseModel):
    service: str
    request: str


class IncidentRequest(BaseModel):
    service: str
    metrics: dict | None = None
    logs: dict | None = None
    traces: dict | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/aiops/diagnose")
def diagnose(payload: DiagnoseRequest) -> dict[str, object]:
    insight = AIOpsAgent().translate(payload.request)
    return {
        "service": payload.service,
        "intent": insight.intent,
        "promql": insight.promql,
        "logql": insight.logql,
        "confidence": insight.confidence,
        "summary": insight.summary,
    }


@app.post("/aiops/incident")
def incident(payload: IncidentRequest) -> dict[str, object]:
    result = AIOpsAgent().analyze_incident(
        payload.service,
        metrics=payload.metrics,
        logs=payload.logs,
        traces=payload.traces,
    )
    return result.to_dict()
