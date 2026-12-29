# Changelog

Tutte le modifiche rilevanti a **PartSpecs** sono documentate in questo file secondo [Keep a Changelog](https://keepachangelog.com/it/1.1.0/) e [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- **Fase 0 — Setup & DevOps:**
  - Struttura modulare del repository (`backend/`, `frontend/`, `scripts/`, `docs/`).
  - Regole locali del progetto e del team agenti in `AGENTS.md`.
  - Configurazione infrastruttura separata `DEV` (`docker-compose.dev.yml`) e `PROD` (`docker-compose.prod.yml`) con PostgreSQL 16 + `pgvector`, Redis e MinIO.
  - Template variabili `.env.example` con guardia applicativa `APP_ENV` (`backend/app/core/config.py`) e unit test.
  - Pipeline CI GitHub Actions (`.github/workflows/ci.yml`) per backend e frontend.
  - Script PowerShell `scripts/sync-drive.ps1` e `scripts/backup-db-schema.ps1` per backup e mirror verso Google Drive.
