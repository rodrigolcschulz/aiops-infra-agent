$ErrorActionPreference = "Stop"

Write-Host "Parando stack local de observabilidade"
docker compose -f .\docker-compose.observability.yml down
