$ErrorActionPreference = "Stop"

Write-Host "Parando Nexus local"
docker compose -f .\docker-compose.nexus.yml down
