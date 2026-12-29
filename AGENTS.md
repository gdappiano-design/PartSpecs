# AGENTS.md — PartSpecs

## Contesto Progetto
**PartSpecs** analizza disegni tecnici (`PDF`, `DXF`, `DWG`) e matematiche CAD 3D (`STEP`, `IGES`, `STL`, `glTF`), estrae dimensioni (OBB $L \times W \times H$), peso e colore/finitura (RAL), salva le specifiche in un **DB ibrido (`PostgreSQL 16 + pgvector`)**, offre un **Viewer Web 3D/2D** (`Three.js` + `@mlightcad/cad-viewer` + `PDF.js`), calcola le **Unità di Carico (UDC / Load Unit)** e sincronizza i dati validati con **Infor M3**.

- **Workspace locale unico:** `C:\AGY\PartSpecs`
- **Repository GitHub:** `gdappiano-design/PartSpecs`
- **Mirror Google Drive:** `G:\Il mio Drive\Antigravity_project\PartSpecs`

## Stack Confermato
- **Backend & Worker:** Python 3.11+, FastAPI, SQLAlchemy 2 + Alembic, Redis + Arq/Celery
- **Motore CAD / Vision:** OpenCASCADE (`OCP`/`cadquery`), `trimesh`, `ezdxf`, ODA File Converter (DWG→DXF), `PyMuPDF` + Gemini Vision
- **Database & Storage:** PostgreSQL 16 + `pgvector`, MinIO (S3-compatible)
- **Frontend:** React + TypeScript + Vite + Three.js (`@react-three/fiber`) + `@mlightcad/cad-viewer` + `pdfjs-dist`

## Regole Inderogabili (Passi dello Sviluppatore)
1. **Separazione rigorosa DEV vs PROD:**
   - Sviluppa sempre su branch `feature/*` o `fix/*` derivati da `dev`.
   - `main` è il branch di **PRODUZIONE**: mai push diretti, solo merge da `dev` (o `hotfix/*`) dopo test verdi e review di `ocio`.
   - Non puntare MAI DB PROD o Infor M3 PROD durante sviluppo o test (`APP_ENV=dev` usa solo `partspecs_dev` e M3 TEST).
   - Ogni modifica allo schema DB richiede una migrazione Alembic versionata.
2. **Sicurezza & Segreti:**
   - Non committare MAI `.env.dev`, `.env.prod`, credenziali `.ionapi` / M3 o chiavi API.
   - Aggiorna sempre `.env.example` quando aggiungi una nuova variabile d'ambiente.
3. **Qualità, Commenti & GitHub:**
   - Usa **Conventional Commits** (`feat(cad): ...`, `fix(udc): ...`, `docs(m3): ...`, `chore(devops): ...`).
   - Aggiorna `CHANGELOG.md` ad ogni feature/fix rilevante.
   - Ogni invio verso Infor M3 richiede approvazione **Human-in-the-Loop** e audit log idempotente (`m3_sync_log`).
4. **Copia di Backup / Mirror su Google Drive:**
   - Dopo ogni milestone o release, esegui `.\scripts\sync-drive.ps1` per allineare `G:\Il mio Drive\Antigravity_project\PartSpecs` (escludendo `.git`, `.venv`, `node_modules`, volumi dati e file `.env.*` con segreti).

## Squadra Agenti
- `pianif` — Architettura, WBS, contratti API.
- `cad-expert` — Pipeline CAD 3D/2D/PDF, OBB, RAL, viewer WebGL.
- `m3-udc-architect` — Schema `pgvector`, solver UDC, mapping Infor M3.
- `svilup` — Implementazione codice, test, script.
- `ocio` — Code review, sicurezza, verifica DEV/PROD (obbligatorio prima di `dev -> main`).
- `kikka` — UX/UI (**solo su richiesta esplicita del Capo**).
