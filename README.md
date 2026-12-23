# Report Analyzer & Student Career Profile

A Persian-first, right-to-left web application for reviewing student transcripts, collecting educational and career background, and completing a bilingual RIASEC career-interest questionnaire.

The project combines a **FastAPI backend**, **MySQL/MariaDB**, and a **React + Vite frontend**. It currently collects and exports reviewed information; automated career-path recommendations are a future stage, not an implemented feature.

## Features

- Account registration, login, authenticated endpoints, and persistent browser sessions with a default seven-day token lifetime.
- Upload, list, and delete personal transcript images.
- Extract **subject name, credits, and score** from supported Persian transcript layouts using Tesseract and OpenCV. Missing credits default to `1`.
- Review and correct extracted rows before confirming them. Uploading or running OCR alone does **not** save extracted courses into the confirmed grade tables.
- Collect age, education, GPA and its scale, skills, languages, certifications, interests, experience, and work preferences.
- Run a **60-question Persian/English RIASEC interest assessment**, with five response choices and a randomized, non-repeating question order.
- Resume unfinished forms and assessments in the **same account and browser**, including the current field/question, answers, language, and shuffled order.
- Persist completed, explicitly confirmed assessment results and link them to immutable career-profile revisions.
- Block final profile submission until the user completes and confirms an assessment. This rule is enforced by the backend as well as the UI.
- Export the latest confirmed profile and its linked assessment to Excel.
- Keep React components at **100 lines or fewer**, checked by a project script.

## Technology

| Area | Stack |
| --- | --- |
| API | Python, FastAPI, Pydantic |
| Database | SQLAlchemy, Alembic, MySQL/MariaDB, PyMySQL |
| Authentication | JWT, python-jose, Passlib |
| OCR | Tesseract, pytesseract, OpenCV, NumPy, Pillow |
| Frontend | React 19, Vite 6, Lucide icons, Vazirmatn fonts |
| Verification | Python unittest, Node.js test runner, production build and component-size checks |

## Prerequisites

- Python 3.12 or newer.
- Node.js and npm compatible with Vite 6.
- A running MySQL or MariaDB instance.
- Tesseract OCR with the **Persian (`fas`) and English (`eng`) language data** installed for real OCR processing.

Tesseract must be available on `PATH`. Alternatively, set `TESSERACT_CMD` to its executable path before starting the backend. On Windows, the application also checks the conventional `C:\Program Files\Tesseract-OCR\tesseract.exe` location.

## Quick start

### 1. Clone and install backend dependencies

```bash
git clone https://github.com/Abol447/report-analyzer-backend.git
cd report-analyzer-backend
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

Install all three dependency groups:

```bash
python -m pip install -r requirements.txt -r requirements-web.txt -r requirements-ocr.txt
```

### 2. Configure the environment and database

Copy `.env.example` to `.env` in the repository root and fill in the database settings:

```dotenv
DEBUG=false
DATABASE_HOST=127.0.0.1
DATABASE_PORT=3306
DATABASE_USER=your_database_user
DATABASE_PASSWORD=your_database_password
DATABASE_NAME=report_analyzer
SECRET_KEY=replace_with_a_persistent_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

Generate a secret locally, then copy its value into `.env`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Keep this key stable across restarts. If it is omitted, the application generates a temporary key and existing sessions become invalid after a restart. Never commit the real `.env` file.

Create an empty database with Unicode support, using your database administrator account:

```sql
CREATE DATABASE report_analyzer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Apply the migrations:

```bash
python -m alembic upgrade head
```

### 3. Start the backend

From the repository root, with the virtual environment activated:

```bash
python -m uvicorn app.main:app --reload
```

- API: <http://127.0.0.1:8000>
- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

### 4. Start the frontend

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://127.0.0.1:5173>.

The development server proxies `/api` requests to `http://127.0.0.1:8000`. Set `API_PROXY_TARGET` to use another backend during development, or `VITE_API_URL` for a separately deployed frontend. Update backend `CORS_ORIGINS` when the frontend origin changes. See `frontend/.env.example` for frontend configuration.

## User workflow

1. Register and sign in.
2. Upload a clear transcript image and run extraction.
3. Review the subject names, credits, and scores; correct mistakes and explicitly confirm the report.
4. Fill out the educational and career-background form.
5. Select **Start / Continue Assessment** to open the separate assessment page at `#/assessment/riasec`.
6. Answer all 60 questions and confirm submission. Response values are `1` through `5`: Strongly dislike, Dislike, Unsure, Like, and Strongly like.
7. Return to the profile and confirm the final version.
8. Download the Excel file containing the profile and its linked assessment.

The browser stores unfinished drafts separately for each account using `localStorage`. Drafts are not synchronized across devices or browsers. Completed assessments and confirmed profile versions are stored on the server.

## Excel export

`GET /career/export` downloads the current user's latest confirmed career-profile revision with **88 columns**:

| Columns | Content |
| --- | --- |
| 20 | The original 19 background fields plus `Average_Scale` |
| 60 | Individual numeric answers, named `RIASEC_R01` through `RIASEC_C10` |
| 6 | Category totals: R, I, A, S, E, C |
| 2 | Assessment bank version and completion time |

Each category has ten questions, so a category total ranges from **10 to 50**. These totals are not probabilities of career success or percentages of job suitability. Equal totals remain tied.

Each profile revision retains its link to the assessment used at confirmation time. Completing another assessment does not change the answers exported for an existing profile revision. Older profiles without a linked completed assessment must be confirmed as a new revision before they can be exported.

## Main API routes

Use the interactive API documentation for complete request and response schemas. Authenticated requests use `Authorization: Bearer <access_token>`.

| Method | Route | Purpose |
| --- | --- | --- |
| POST | `/users/register` | Register an account |
| POST | `/auth/login` | Sign in and receive an access token |
| GET | `/auth/me` | Read the current user |
| POST | `/documents/upload` | Upload a transcript |
| GET | `/documents` | List the current user's documents |
| DELETE | `/documents/{id}` | Delete an owned document and associated records |
| POST | `/ocr/extract/{document_id}` | Extract draft course rows |
| POST | `/documents/{id}/confirm` | Confirm reviewed course rows |
| GET | `/documents/{id}/grades` | Read confirmed courses |
| GET | `/assessments/riasec/questions` | Read the fixed bilingual question bank |
| POST | `/assessments/riasec/evaluate` | Validate and persist a complete, confirmed assessment |
| GET | `/assessments/riasec/latest` | Read the user's latest completed assessment |
| GET / POST | `/career/submissions` | List or confirm career-profile revisions |
| GET | `/career/submissions/{id}` | Read an owned revision |
| GET | `/career/export` | Download the latest confirmed profile and linked assessment |

Assessment submissions include a bank version, 60 distinct question IDs and values, explicit confirmation, and an optional UUID `attempt_id`. The frontend supplies an attempt ID so retrying the same completed submission is idempotent. Final career submissions require an owned, completed `assessment_id` for the current bank version.

## Project layout

```text
app/
  api/routers/         # Authentication, documents, OCR, profiles and assessments
  core/                # Settings, database and authentication primitives
  data/assessments/     # Versioned bilingual question banks
  models/              # SQLAlchemy models
  schemas/             # Request validation
  repositories/        # Data access
  services/            # OCR, review, assessment, profile and Excel logic
alembic/versions/       # Database migrations
frontend/
  src/components/      # Small, reusable React components
  src/hooks/           # API and workflow state
  src/pages/           # Authentication, dashboard and assessment pages
  src/lib/             # Formatting, draft storage and questionnaire helpers
  src/styles/          # RTL layouts and responsive styling
  tests/               # Frontend unit tests
tests/                 # Backend and OCR tests
docs/                  # OCR notes and database-design references
```

## Checks

Run backend tests from the repository root after configuring `.env`:

```bash
python -m unittest discover -s tests
```

The authentication, profile and assessment tests use temporary SQLite databases. Tests that require private local transcript images are skipped when those images are unavailable; personal transcript fixtures are intentionally excluded from this repository.

Run frontend checks from `frontend/`:

```bash
npm test
npm run check:components
npm run build
```

For OCR evaluation with your own manually checked reference data, use `benchmark_ocr.py`. Its default local reference file and uploaded report images are private development data and are not distributed. See [OCR notes](docs/OCR.md) for the reference format and benchmark workflow.

## Scope and limitations

- The frontend supports transcript images up to 10 MB, including JPG, PNG and JFIF. PDF extraction is not enabled in the current UI.
- OCR depends on image quality and supported table layouts; manual review is required. No universal accuracy percentage is guaranteed.
- The assessment measures self-reported career interests. It is not a clinical personality diagnosis, an ability test, or a validated system for automatically determining someone's career.
- The user-entered target career path is separate from any future system-generated recommendation.
- This repository contains application code and versioned question content, not uploaded student reports, database dumps, generated datasets, credentials, or personal development exports.

## Assessment content and attribution

The English activities were transcribed from the user-supplied Interest Profiler worksheet image. The question bank records the source, project-specific item IDs and translation status. Version 2 uses the same activities with a five-point response format; the Persian translation and this adaptation have not been independently validated.

The underlying O*NET Career Exploration Tools originate from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). O*NET® is a trademark of USDOL/ETA. The Report Analyzer project translated and organized the content; USDOL/ETA has not approved, endorsed, or tested these modifications.

- [Official O*NET Interest Profiler information](https://www.onetcenter.org/IP.html)
- [O*NET Career Exploration Tools licenses and developer terms](https://www.onetcenter.org/license_tools.html)

Assessment content remains subject to its applicable third-party license. No repository-wide software license file has been assigned in this project.
