# AD Caregiver

> A digital human that does more than speak: it remembers, understands, and stays with the user.

![Python](https://img.shields.io/badge/Python-3.8.2-1f6feb?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-16a085?style=for-the-badge)
![MySQL](https://img.shields.io/badge/MySQL-Data-0b7285?style=for-the-badge)
![DeepSeek](https://img.shields.io/badge/DeepSeek-LLM-ff6b35?style=for-the-badge)
![Vosk](https://img.shields.io/badge/Vosk-STT-5c7cfa?style=for-the-badge)
![SiliconFlow](https://img.shields.io/badge/SiliconFlow-TTS-2f9e44?style=for-the-badge)

---

## What This Project Is

AD Caregiver is a backend system designed for Alzheimer care scenarios. It connects account management, digital human profiles, speech recognition, speech synthesis, LLM conversation, and file management into one complete loop.

One-line flow:

**Upload voice and profile assets -> create a digital human -> ask by voice -> transcribe speech -> generate answer with DeepSeek -> synthesize voice reply -> store chat history.**

---

## Core Capability Matrix

### New: Care Record and Family Collaboration
- Text or browser speech input for daily care observations
- DeepSeek converts raw notes into an editable structured draft
- Human confirmation before a record or generated task is persisted
- Shared tasks with assignee, deadline, priority, and status
- Daily or weekly handoff summaries from confirmed records only
- Knowledge-base Q&A with source markers and an explicit no-evidence refusal
- Separate SQLite storage so the new MVP can run without migrating the legacy MySQL database

### 1) Full Digital Human Lifecycle
- Create and manage digital human profiles with name, description, gender, age, avatar, and training audio
- Pagination, search, detail query, update, and delete
- Visibility logic across bound user relationships
- Local temporary fallback mode when database operations fail

### 2) Multi-Modal Voice Interaction
- Offline speech-to-text using local Vosk models
- Audio preprocessing pipeline (resample to 16kHz, convert to mono)
- DeepSeek for conversational response generation
- SiliconFlow TTS integration to generate and persist mp3 output

### 3) File and Knowledge Asset Management
- Image upload (avatars)
- Reference audio, training audio, and recorded audio upload
- Document querying endpoints
- Automatic chat transcript persistence to text files and database records

### 4) User and Access Layer
- Registration and login APIs
- Role model: patient and administrator
- Admin-to-patient binding support
- Foundation-level JWT utilities and dependency hooks present in codebase

---

## Architecture

```mermaid
flowchart LR
    A[Frontend or Client] --> B[FastAPI Router]
    B --> C[Service Layer]
    C --> D[DatabaseManager]
    D --> E[(MySQL)]

    C --> F[Vosk STT]
    C --> G[DeepSeek API]
    C --> H[SiliconFlow TTS]

    C --> I[Static Storage]
    I --> J[avatars]
    I --> K[audio]
    I --> L[documents]
```

---

## API Map

Global prefix: `/api/v1`

- `/auth`
  - `POST /register` user registration
  - `POST /login` user login
- `/digital`
  - Digital human CRUD, pagination, and search
- `/voice`
  - `POST /train/{digital_human_id}` submit voice training
  - `POST /generate/{digital_human_id}` generate reply audio
- `/deepseek`
  - `POST /chat` LLM conversation endpoint
- `/files`
  - Image and multi-type audio upload endpoints
- `/documents`
  - `GET /user/{user_id}` fetch user documents
- `/care`
  - `POST /records/draft` use DeepSeek to create an editable draft
  - `POST /records/confirm` save a human-confirmed record and its tasks
  - `GET /records` list confirmed care records
  - `GET/PATCH /tasks` coordinate family tasks
  - `POST /summaries` generate a daily or weekly handoff summary
  - `POST/GET /sources` manage reviewed team knowledge
  - `POST /ask` answer only from stored sources and return citations

Browser demo: `http://127.0.0.1:8000/care`

The browser demo also includes a digital-human companion tab. It supports
multi-turn DeepSeek chat, browser speech input, and browser text-to-speech
without requiring the legacy Tkinter client, MySQL, SiliconFlow, or voice
cloning. Voice input and reply reading use browser capabilities and do not
require another API key.

## Quick Start on Windows

```powershell
./scripts/setup.ps1
```

Copying happens automatically on first setup. Open `app_latest/.env` and fill:

```dotenv
DEEPSEEK_API_KEY=your_deepseek_token_here
```

Then start the app:

```powershell
./scripts/start.ps1
```

Open `http://127.0.0.1:8000/care` for the care-assistant demo or
`http://127.0.0.1:8000/docs` for the API documentation. Voice cloning is outside
the current MVP scope; leave `TTS_API_KEY` empty. Never commit
`app_latest/.env`.

---

## Key Engineering Design

### Startup Self-Check
At application startup, the system automatically:
- Checks and creates the target database
- Checks and creates static directory structure
- Establishes database connectivity

### Clear Layering
- API layer handles protocol and validation
- Service layer orchestrates business workflows
- DB layer centralizes persistence and schema patching logic

### Operational Friendliness
- Request logging middleware tracks route, status code, and latency
- Unified static file mounting for local deployment and debugging

---

## Directory Snapshot

- `main.py`: app entrypoint and lifecycle hooks
- `api/v1/`: business endpoints
- `services/`: core orchestration logic
- `db/`: connection, schema, queries, persistence
- `models/` + `schemas/`: data and interface models
- `static/`: uploaded and generated assets

---

## Current Highlights

- End-to-end voice interaction loop is complete
- Offline STT support enables private and weak-network deployment scenarios
- Fallback ideas in service layer improve resilience
- Supports both structured business data and unstructured media assets

---

## Evolution Suggestions

- Standardize password strategy to bcrypt and remove SHA-256 login path
- Remove hardcoded secrets from source code and enforce env-based config
- Unify database access style to reduce mixed ORM and raw SQL complexity
- Add strict auth dependencies to upload and critical write endpoints
- Add automated tests for auth, digital human CRUD, and voice pipeline

---

## A Line With Attitude

The strongest part of this project is not wiring APIs together. It is turning AI capabilities into real caregiving power:

**A digital human that talks is only the start. A digital human that understands, remembers, and keeps showing up is the mission of AD Caregiver.**
