# PartSpecs — CAD Specs Extraction, Vector DB, 3D/2D Viewer & UDC for Infor M3

Piattaforma industriale per l'analisi automatica di disegni tecnici (`PDF`, `DXF`, `DWG`) e matematiche CAD 3D (`STEP`, `IGES`, `STL`, `glTF`), estrazione di **dimensioni, peso e colore/finitura**, archiviazione in **Database Vettoriale Ibrido (`PostgreSQL + pgvector`)**, visualizzazione web **3D/2D**, calcolo delle **Unità di Carico (UDC / Load Unit)** e sincronizzazione controllata verso **Infor M3**.

## Architettura

- **Backend & Worker:** Python 3.11+, FastAPI, Redis, OpenCASCADE (`OCP`), `ezdxf`, ODA File Converter, `PyMuPDF`, Gemini Vision
- **Database & Storage:** PostgreSQL 16 + `pgvector`, MinIO (S3-compatible)
- **Frontend & Viewer:** React + TypeScript + Vite + `Three.js` (3D `.glb` + overlay OBB/UDC) + `@mlightcad/cad-viewer` (2D `DXF`) + `PDF.js`

## Ambienti Separati (`DEV` vs `PROD`)

| Parametro | SVILUPPO (`DEV`) | PRODUZIONE (`PROD`) |
| :--- | :--- | :--- |
| Branch Git | `dev` | `main` (tag `vX.Y.Z`) |
| File env | `.env.dev` (locale, gitignored) | `.env.prod` (locale/server, gitignored) |
| Compose | `docker-compose.dev.yml` | `docker-compose.prod.yml` |
| Database | `partspecs_dev` | `partspecs_prod` |
| Infor M3 | `M3 TEST` / Export locale | `M3 PROD` |

### Avvio Rapido Ambiente DEV

```powershell
# 1. Crea .env.dev dal template (compila le tue chiavi locali)
Copy-Item .env.example .env.dev

# 2. Avvia infrastruttura DEV (PostgreSQL+pgvector, Redis, MinIO)
docker compose -f docker-compose.dev.yml --env-file .env.dev up -d
```

### Mirror & Backup su Google Drive

```powershell
.\scripts\sync-drive.ps1
```
Allinea `C:\AGY\PartSpecs` → `G:\Il mio Drive\Antigravity_project\PartSpecs` escludendo `.git`, `.venv`, `node_modules`, volumi dati e file `.env.dev`/`.env.prod`.

## Roadmap

- **Fase 0:** Setup repo GitHub (`main`/`dev`), Docker DEV/PROD, CI, mirror Drive *(corrente)*
- **Fase 1:** Pipeline estrazione CAD/PDF + schema `PostgreSQL + pgvector`
- **Fase 2:** Web App React + Viewer 3D/2D + validazione Human-in-the-Loop
- **Fase 3:** Motore calcolo UDC (Load Unit) + simulazione 3D
- **Fase 4:** Export M3-ready → Connettore Infor ION API (`MMS001MI`, `MMS015MI`, `MMS053MI`)
