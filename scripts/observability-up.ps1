$ErrorActionPreference = "Stop"

Write-Host "Subindo stack local de observabilidade"
docker compose -f .\docker-compose.observability.yml up -d

Write-Host "Prometheus: http://localhost:9090"
Write-Host "Grafana:    http://localhost:3000 (admin/admin)"
Write-Host "Loki:       http://localhost:3100"
Write-Host "Jaeger:     http://localhost:16686"
