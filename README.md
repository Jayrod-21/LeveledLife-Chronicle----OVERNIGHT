# LeveledLife Chronicle

**Version:** v0.2.0 | **Status:** Phase 1 Complete — Foundation & Infrastructure

A gamified life OS inspired by Solo Leveling. Transform real-life activities, journaling, and skill development into RPG mechanics — XP, levels, class assignments, skill trees, and an evolving anime-style avatar.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + TypeScript |
| Backend | FastAPI (Python) |
| Database | PostgreSQL 16 |
| Transcription | OpenAI Whisper API |
| AI Analysis | Claude Sonnet 4.6 |
| Containers | Docker Compose |

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose installed
- API keys for OpenAI and Anthropic (optional for Phase 1)

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd LeveledLife-Chronicle----OVERNIGHT
   ```

2. **Create your environment file:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set your database password and API keys.

3. **Start all services:**
   ```bash
   docker-compose up --build
   ```

4. **Verify everything is running:**
   - Backend API: [http://localhost:8000](http://localhost:8000)
   - API Docs (Swagger): [http://localhost:8000/docs](http://localhost:8000/docs)
   - Health Check: [http://localhost:8000/health](http://localhost:8000/health)
   - Frontend: [http://localhost:3000](http://localhost:3000)

### Stopping Services

```bash
docker-compose down
```

To also remove the database volume (full reset):
```bash
docker-compose down -v
```

## Project Structure

```
.
├── docker-compose.yml          # Container orchestration
├── .env.example                # Environment variable template
├── backend/
│   ├── Dockerfile              # Backend container config
│   ├── requirements.txt        # Python dependencies
│   ├── alembic.ini             # Migration configuration
│   ├── alembic/
│   │   ├── env.py              # Alembic environment setup
│   │   └── versions/           # Migration scripts
│   └── app/
│       ├── main.py             # FastAPI application entry point
│       ├── core/
│       │   ├── config.py       # Settings from environment variables
│       │   └── database.py     # SQLAlchemy engine and session
│       ├── models/             # SQLAlchemy ORM models (9 tables)
│       │   ├── user.py
│       │   ├── character_stats.py
│       │   ├── skill.py
│       │   ├── skill_tree.py
│       │   ├── journal_entry.py
│       │   ├── achievement.py
│       │   ├── questionnaire_response.py
│       │   ├── narrative_entry.py
│       │   └── office_state.py
│       ├── api/                # API route handlers
│       └── services/           # Business logic layer
└── frontend/
    ├── Dockerfile              # Frontend container config
    ├── package.json            # Node dependencies
    ├── public/
    │   └── index.html
    └── src/
        ├── index.tsx           # React entry point
        ├── App.tsx             # Root component
        ├── index.css           # Global dark theme styles
        └── App.css             # App component styles
```

## Database Schema

9 tables with `user_id` on all data tables (multi-user ready):

| Table | Purpose |
|-------|---------|
| `users` | Player identity and avatar configuration |
| `character_stats` | Global level, XP, class, subclass |
| `skills` | Individual skill levels and XP |
| `skill_trees` | Hierarchical skill tree structures (JSONB) |
| `journal_entries` | Voice transcripts and AI analysis |
| `achievements` | Detected and confirmed achievements |
| `questionnaire_responses` | Daily/weekly questionnaire data |
| `narrative_entries` | AI-generated autobiography prose |
| `office_state` | Virtual office items and layout |

## Development Phases

- [x] **Phase 1** — Foundation & Infrastructure (Docker, DB schema, FastAPI skeleton)
- [ ] **Phase 2** — Gamification Engine (XP, leveling, class assignment)
- [ ] **Phase 3** — Journal & AI Pipeline (Whisper, Claude analysis)
- [ ] **Phase 4** — Frontend Status Screen & Core UI
- [ ] **Phase 5** — Avatar System (SVG layers)
- [ ] **Phase 6** — Office Environment
- [ ] **Phase 7** — Skill Trees UI
- [ ] **Phase 8** — Chronicle (Narrative View)
- [ ] **Phase 9** — Polish & Testing
- [ ] **Phase 10** — SaaS & Multi-User

---

*"The system has recognized your growth."*
