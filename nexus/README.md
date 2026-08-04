# Nexus no projeto

Este diretório documenta o uso do Nexus para a demo.

Objetivo:
- Hospedar artefatos internos (imagens, pacotes e modulos).
- Atuar como proxy/cache de registries publicos.
- Melhorar reproducibilidade em pipelines CI/CD.

Subir localmente:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\nexus-up.ps1
```

Parar:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\nexus-down.ps1
```
