$ErrorActionPreference = "Stop"

Write-Host "[1/4] Terraform init (backend local, sem estado remoto)"
terraform -chdir=terraform init -backend=false

Write-Host "[2/4] Terraform fmt"
terraform -chdir=terraform fmt -check

Write-Host "[3/4] Terraform validate"
terraform -chdir=terraform validate

Write-Host "[4/4] Terraform plan (sem apply)"
terraform -chdir=terraform plan -refresh=false -lock=false -var-file="demo.tfvars"

Write-Host "Demo concluida. Nenhum recurso foi aplicado."
