$ErrorActionPreference = "Stop"

Write-Host "Subindo Nexus local via Docker Compose"
docker compose -f .\docker-compose.nexus.yml up -d

Write-Host "Nexus disponivel em http://localhost:8081"
Write-Host "Primeiro startup pode levar alguns minutos."
