# ValencIA Tennis Performance AI

> Main project README, product specification, and step-by-step development plan. Treat this document as the single source of truth. Work through the phases in order, verify each result, and update the checklists as the project progresses.

**Document version:** 1.1  
**Status:** Development plan / initial specification  
**First target platform:** Responsive web application  
**Future clients:** Native mobile application and Telegram bot  
**Development environment:** Windows  
**Initial operating principle:** Keep development beginner-friendly and avoid mandatory paid subscriptions.

---

# Quick start

Requirements: Python 3.13 and Node.js 26 LTS. Run the commands in PowerShell from the project folder.

**First time only**

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
cd ..\frontend
npm.cmd ci
```

**Backend** (first window; the second command creates or updates the database)

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

**Frontend** (second window)

```powershell
cd frontend
npm.cmd run dev
```

Open http://127.0.0.1:5173 and create your profile. API documentation: http://127.0.0.1:8000/docs.

**Checks**

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
cd ..\frontend
npm.cmd run build
```

**Backup, restore and password reset** (from `backend`; stop the server before restoring)

```powershell
.\.venv\Scripts\python.exe -m app.backup create
.\.venv\Scripts\python.exe -m app.backup restore ..\data\backups\FILE.db
.\.venv\Scripts\python.exe -m app.reset_password
```

If the project folder is nested deeply, Windows may refuse long paths during installation. Keep the project in a short path such as `C:\Users\YOU\Valencia-Tennis`.

See also the [data dictionary](docs/data-dictionary.md) and [decisions](docs/decisions.md).

---

# 0. How to use this README

1. This README is the single source of truth for the current plan and project decisions.
2. Complete one small, clearly defined task at a time.
3. Do not move to the next phase until the current phase runs and has been verified.
4. If a command fails, stop and investigate that exact error. Do not continue installing things blindly.
5. Give Windows PowerShell commands unless another terminal is explicitly required.
6. Do not assume the computer has a particular amount of RAM, disk space, or administrator access. Check first.
7. Do not install the entire technology stack at once. Add tools only when they are needed.
8. Build a reliable product foundation with manual data entry first. Integrate Garmin and WHOOP only after the database and core workflows work.
9. Never commit passwords, API keys, access tokens, or personal data to Git.
10. At the end of each work session, record what was implemented, which commands work, what was tested, and what remains.

## Task status conventions

- `[ ]` Not started.
- `[x]` Completed and verified.
- `[!]` Blocked or requires a decision.
- `[~]` Started but not completed.

Do not mark a task `[x]` just because code was written. It must also be run and checked.

## 0.1 Instructions for the developer using Claude

Claude is a coding assistant, not a reason to skip verification. Use the following rules throughout the project:

- Read this entire README before making architectural or product decisions. If the repository already contains code, inspect it before changing anything.
- Treat the requirements and decisions in this README as authoritative. Do not silently replace the stack, remove features, or expand the scope.
- Work in small, reviewable steps. Before editing, state the goal and the files expected to change. Avoid unrelated refactoring.
- Do not generate the whole application in one response. Implement one milestone or one small vertical slice at a time.
- Do not claim that a feature works unless you have run the relevant command or test. If you cannot run it, say so explicitly and provide the exact verification command.
- Never invent API credentials, device data, test results, user information, or provider capabilities.
- Ask before introducing a paid service, a new major dependency, a database migration with data-loss risk, or a change to an agreed architecture.
- Prefer simple, maintainable code over premature abstraction or complex patterns.
- Keep frontend and backend contracts consistent. Update types, schemas, API documentation, and tests when a contract changes.
- Add or update tests for business logic and data validation. Do not weaken or delete tests merely to make a build pass.
- Use environment variables for configuration. Keep `.env` local and provide `.env.example` with placeholder values only.
- Never put real athlete data, secrets, or tokens in prompts, screenshots, logs, fixtures, or Git commits.
- After each task, report: files changed, behavior implemented, commands executed, test results, known limitations, and the next smallest task.
- Update this README's checklists and development log only after the work has actually been verified.

### Suggested initial prompt for Claude

Paste this into Claude at the beginning of a coding session:

> Read the project's README completely before doing any work. First inspect the current repository and summarize its state. Follow the README as the source of truth. Do not change the agreed stack or scope without asking. Work on only the next unfinished task, in small steps. Before editing, tell me what you plan to change. After editing, run the relevant checks and report exact results. If something fails, stop and debug that issue rather than continuing blindly. Do not invent successful test results, credentials, data, or API capabilities. Update the README checklist and development log only after verification.

If using Claude Code, start it from the project root so it can inspect the repository. Review its proposed file changes and terminal commands before accepting them. If using Claude in a browser, provide the README and the relevant source files, and run the suggested commands locally in PowerShell.

---

# Part I. Product definition and scope

## 1. What we are building

**ValencIA Tennis Performance AI** is a personal tennis performance tracking system. It brings match results, training sessions, physical workload, recovery, sleep, nutrition, and hydration data together in one place.

The main goal is to make an athlete's development measurable: track progress, identify patterns, compare periods, and generate understandable reports for the player and, when needed, their coach.

## 1.1 Confirmed product decisions

| Area | Decision |
|---|---|
| Initial use case | Personal use — start with one player |
| Devices | Garmin and WHOOP are both considered in the architecture |
| First platform | Responsive web application |
| Future platforms | Separate mobile app and Telegram bot |
| Development environment | Windows |
| Mandatory paid services | Avoid them |
| First data sources | Manual entry and CSV import |
| Automatic device integrations | After the MVP, subject to API access and provider terms |

## 1.2 MVP scope

The MVP is the smallest useful version that can be tested with real data.

The MVP includes:

- Personal player profile.
- Dashboard overview.
- Training log.
- Match and tournament log.
- Basic training-load metrics.
- Manual sleep and recovery tracking.
- Manual data entry and CSV import.
- Progress charts.
- Date filters.
- Weekly overview.
- CSV data export.
- Authentication for personal access.
- Database backup procedure.

## 1.3 Explicitly out of scope for the first MVP

- Native Android application.
- Native iOS application.
- Telegram bot.
- Automatic live tournament scoring.
- Complex autonomous AI agents.
- Automatic workout prescriptions.
- Medical diagnosis.
- Automatic decisions about whether a player is fit to compete.
- Commercial integrations that require paid access.
- Multi-user academy management platform.

These features may be considered later if the core product proves useful.

## 2. Main user workflows

### Workflow A — Add a training session

1. The player opens the web application.
2. They navigate to **Training**.
3. They select **Add training session**.
4. They enter the date, type, duration, and subjective intensity.
5. They can optionally add notes and heart-rate information.
6. They save the record.
7. The session appears in the training log and is included in statistics.

### Workflow B — Add a match

1. The player opens **Matches**.
2. They enter the opponent, date, tournament, and round.
3. They enter the score by sets.
4. They optionally enter match statistics.
5. They save the match.
6. The match is included in win/loss statistics.

### Workflow C — Review recovery

1. The player opens **Recovery**.
2. They select a date.
3. They enter sleep, subjective fatigue, and any available measurements.
4. They can optionally enter HRV, resting heart rate, and Recovery Score.
5. The system saves the original values and their source.
6. Charts show daily and weekly trends.

### Workflow D — Review progress

1. The player opens the Dashboard.
2. They choose a period: 7, 30, 90 days, or a custom date range.
3. They see the number of sessions and matches, duration, and other metrics.
4. They open a chart or table for details.
5. They compare periods.

---

# Part II. Architecture

## 3. First-version architecture

Start with a conventional web application with a separate frontend and backend.

```text
                       PLAYER
                          |
                     Web Browser
                  (desktop / mobile)
                          |
                       FRONTEND
                   React + TypeScript
                          |
                       HTTP API
                          |
                       BACKEND
                         FastAPI
                          |
                  Application Logic
                          |
                       DATABASE
                    SQLite initially
                          |
                   CSV Import / Export

                 Later integrations:
                      Garmin API
                      WHOOP API
```

### 3.1 Frontend

The frontend is the part of the application displayed in the browser.

Proposed stack:

- **React** — component-based user interface.
- **TypeScript** — JavaScript with static type checking.
- **Vite** — development server and build tool.
- **CSS** — styling.
- **Recharts or Plotly** — charts. Choose one when implementing the analytics interface; do not install both without a reason.

Requirements:

- Responsive layout.
- Usable on smartphone screens.
- Clear navigation.
- Forms with field validation.
- Loading, success, empty, and error states.
- No fake data in real user reports.
- Accessible labels and sensible keyboard navigation.

### 3.2 Backend

The backend receives requests, validates data, applies business rules, and communicates with the database.

Proposed stack:

- **Python**.
- **FastAPI** — HTTP API framework.
- **Pydantic** — request and response validation.
- **SQLAlchemy** — database access.
- **Alembic** — database schema migrations.
- **pytest** — automated tests.

### 3.3 Database

For initial local development:

- **SQLite** — a simple local database file that does not require a separate database server.

For a more serious production deployment:

- **PostgreSQL** — a separate database server.

Move to PostgreSQL in a dedicated phase. Do not install it at the very beginning. Keep database access behind SQLAlchemy so that changing database engines later is manageable.

### 3.4 Integrations

Potential future integrations:

- **Garmin** — through officially available Garmin programs/APIs.
- **WHOOP** — through the WHOOP API and OAuth, if the application obtains the required access.
- **CSV** — fallback and portable data import/export method.

Owning a Garmin or WHOOP device does not automatically guarantee free API access. Before implementation, check current documentation, eligibility, permissions, rate limits, and terms. Never bypass official API restrictions.

### 3.5 Future clients

After the web product is stable:

```text
                    Shared Backend API
                           |
              +------------+------------+
              |            |            |
            Web App     Mobile App   Telegram Bot
            Browser     iOS/Android   Telegram
```

All clients must use the same backend API and access-control rules. Do not duplicate business logic in the mobile application or Telegram bot.

## 4. Proposed repository structure

Create folders gradually as they become necessary. Do not create empty folders for every future feature on day one.

```text
Valencia-Tennis/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- main.py
|   |-- tests/
|   |-- requirements.txt
|   |-- .env.example
|
|-- frontend/
|   |-- src/
|   |   |-- components/
|   |   |-- pages/
|   |   |-- services/
|   |   |-- types/
|   |   |-- App.tsx
|   |   |-- main.tsx
|   |-- package.json
|
|-- docs/
|   |-- product-spec.md
|   |-- data-dictionary.md
|   |-- decisions.md
|
|-- data/
|   |-- imports/
|   |-- exports/
|
|-- .gitignore
|-- README.md
```

The `data` directory must not be committed when it contains personal sports data. Local database files must also be excluded from Git.

---

# Part III. Development roadmap

## 5. Phase 0 — Check the computer

**Goal:** Confirm that the Windows computer is ready for development.

### 5.1 Check the Windows version

1. Press `Win + R`.
2. Enter `winver`.
3. Press Enter.
4. Record the Windows version.

### 5.2 Check RAM and system type

1. Press `Win + I`.
2. Open **System → About**.
3. Find **Installed RAM**.
4. Find **System type**.

### 5.3 Check available disk space

1. Open File Explorer.
2. Select **This PC**.
3. Check the available space on the drive where the project will live.

### 5.4 Check PowerShell

1. Open the Start menu.
2. Search for Windows PowerShell or Terminal.
3. Open it.
4. Run:

```powershell
$PSVersionTable.PSVersion
```

### Phase 0 completion criteria

- [x] Windows version is known.
- [x] RAM amount is known.
- [x] System type is known (normally 64-bit).
- [x] Available disk space is known.
- [x] PowerShell launches successfully.

**Do not install development tools until these checks are complete.**

## 6. Phase 1 — Install the initial tools

Install only what is required for the first backend launch.

### 6.1 Python

Recommended starting version: Python 3.13.x, 64-bit, if supported by the computer.

Official download: https://www.python.org/downloads/windows/

Steps:

1. Open the official website.
2. Find a stable Python 3.13.x Windows release.
3. Download the Windows installer (64-bit).
4. Run the installer.
5. Enable **Add Python to PATH** if the option is available.
6. Select **Install Now**.
7. Wait for installation to finish.
8. Close and reopen PowerShell.

Verify:

```powershell
python --version
```

Expected result: Python 3.13.x.

If `python` is not recognized, do not immediately reinstall Python. First try:

```powershell
py --version
```

### 6.2 Visual Studio Code

Official download: https://code.visualstudio.com/

Steps:

1. Download the User Installer for Windows.
2. Run the installer.
3. Use the standard installation options.
4. Open Visual Studio Code.

Verify in PowerShell:

```powershell
code --version
```

If `code` is not recognized, open VS Code from the Start menu. This does not block development.

### 6.3 VS Code extensions

Initially, install only:

- **Python** (Microsoft).
- **Pylance** (Microsoft).

To install:

1. Open VS Code.
2. Select the Extensions icon.
3. Search for the extension name.
4. Confirm the publisher is Microsoft.
5. Select Install.

Do not install extensions from unknown publishers without a clear reason.

### Phase 1 completion criteria

- [x] Python is installed.
- [x] `python --version` displays a version.
- [x] VS Code launches.
- [ ] Python extension is installed.
- [ ] Pylance extension is installed.

## 7. Phase 2 — Create the project and first backend

**Goal:** Create a minimal server that runs locally.

### 7.1 Create the project folder

Open PowerShell and run:

```powershell
mkdir $HOME\Valencia-Tennis
cd $HOME\Valencia-Tennis
```

Verify the current directory:

```powershell
Get-Location
```

### 7.2 Open the folder in VS Code

```powershell
code .
```

If the command does not work, open VS Code from the Start menu and select **File → Open Folder**, then choose `Valencia-Tennis`.

### 7.3 Create the backend folder

From the project root:

```powershell
mkdir backend
cd backend
```

### 7.4 Create a Python virtual environment

```powershell
python -m venv .venv
```

A virtual environment keeps this project's dependencies separate from other Python projects.

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, do not change the system execution policy blindly. Share the exact error first. A safe process-scoped workaround or direct use of the virtual environment's Python executable can be considered.

After activation, the terminal prompt will usually begin with `(.venv)`.

### 7.5 Update pip

```powershell
python -m pip install --upgrade pip
```

### 7.6 Install the minimum backend packages

```powershell
pip install fastapi "uvicorn[standard]"
```

### 7.7 Create the first server file

In VS Code:

1. Open the `backend` folder in the Explorer.
2. Select New File.
3. Name it `main.py`.
4. Add:

```python
from fastapi import FastAPI

app = FastAPI(
    title="ValencIA Tennis Performance AI",
    version="0.1.0",
    description="Personal tennis performance tracking API",
)


@app.get("/")
def read_root():
    return {
        "message": "ValencIA Tennis Performance AI API is running"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}
```

Save with `Ctrl + S`.

### 7.8 Run the backend

Make sure PowerShell is in the `backend` directory and the virtual environment is active.

```powershell
python -m uvicorn main:app --reload
```

This was the command for the first single-file server. The application has since moved to `backend/app`, so it now starts with `app.main:app` as shown in the Quick start.

Open these URLs in a browser:

- http://127.0.0.1:8000/
- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs

The first page should display the API message. `/health` should return `{"status":"ok"}`. `/docs` should display interactive API documentation.

Stop the server by returning to PowerShell and pressing `Ctrl + C`.

### Phase 2 completion criteria

- [x] Project folder exists.
- [x] Backend folder exists.
- [x] Virtual environment activates.
- [x] FastAPI is installed.
- [x] Server starts.
- [x] `/health` returns `{"status":"ok"}`.
- [x] Swagger documentation opens.

## 8. Phase 3 — Design the data model

**Goal:** Decide what information the application stores before building complex screens.

### 8.1 Player profile

Initial fields:

- Internal ID.
- Name or nickname.
- Date of birth — optional.
- Dominant hand.
- One-handed or two-handed backhand.
- Level/category — optional.
- Preferred court surface.
- Profile creation date.

Collect only personal information that is genuinely needed.

### 8.2 Training session

Proposed fields:

- ID.
- Date and time.
- Type: tennis, physical conditioning, strength, cardio, or recovery.
- Duration in minutes.
- Subjective intensity (RPE, 1–10).
- Notes.
- Data source: `manual`, `Garmin`, `WHOOP`, or `CSV`.
- Creation and update timestamps.

Derived metric:

```text
session_load = duration_minutes × RPE
```

This is a simplified estimate of internal training load. It is not a medical metric or a universal measure of training stress.

### 8.3 Match

- ID.
- Date.
- Opponent.
- Tournament.
- Round.
- Surface.
- Match format.
- Result: `win`, `loss`, or `unknown`.
- Score by sets.
- Notes.

Optional statistics, when available:

- Aces.
- Double faults.
- First serves: attempts and successful serves.
- Points won on first and second serve.
- Break points.
- Unforced errors.
- Winners.

Optional statistics must never prevent the player from saving a basic match result.

### 8.4 Daily recovery

- Date.
- Sleep duration.
- Subjective sleep quality.
- Subjective fatigue.
- Muscle soreness.
- Subjective stress score.
- HRV.
- Resting heart rate.
- Recovery Score, if provided by a device.
- Data source.
- Notes.

Store the unit of measurement and source for each metric.

### 8.5 Nutrition and hydration

The first MVP needs only a simple log:

- Date and time.
- Entry type.
- Description.
- Water amount in millilitres, if known.
- Notes.

Calories and macronutrients can be added later. Do not turn the application into a medical or dietetics tool.

### 8.6 Data quality rules

Keep these data categories distinct:

1. **Measured value** — obtained from a device or entered from a reliable source.
2. **Subjective assessment** — perceived condition, fatigue, or RPE.
3. **Calculated value** — computed by the application.
4. **AI interpretation** — a model-generated explanation or hypothesis.

These categories must be distinguishable in both the interface and the database. Preserve original values and sources; do not silently overwrite measurements with calculated or AI-generated values.

## 9. Phase 4 — Database

**Goal:** Ensure information remains available after the application restarts.

Use SQLite initially.

Proposed tables:

- `players`
- `training_sessions`
- `matches`
- `match_stats`
- `daily_recovery`
- `nutrition_logs`
- `device_connections` — later
- `data_imports` — later

Implementation sequence:

1. Install SQLAlchemy.
2. Create the SQLite connection/configuration.
3. Define database models.
4. Create the tables.
5. Test inserting a record.
6. Test reading a record.
7. Test updating and deleting a record.
8. Add automated tests.
9. Add Alembic for schema migrations when the project structure is ready.

The database file and real user data must be excluded from Git.

## 10. Phase 5 — Frontend

**Goal:** Build the web interface.

Create the frontend separately from the backend.

Proposed application sections:

1. Dashboard.
2. Training.
3. Matches.
4. Recovery.
5. Nutrition.
6. Reports.
7. Settings.

Implementation sequence:

1. Install Node.js LTS from the official website.
2. Verify `node --version` and `npm --version`.
3. Create a React + TypeScript project using Vite.
4. Run the starter page.
5. Configure routing.
6. Create shared navigation.
7. Create training and match forms.
8. Connect the frontend to FastAPI.
9. Add API error handling.
10. Check the layout at mobile screen widths.

Official Node.js website: https://nodejs.org/

Do not install Node.js before it is needed.

## 11. Phase 6 — Analytics and charts

Planned metrics:

### Training

- Number of sessions in a selected period.
- Total duration.
- Average duration.
- Total `session_load`.
- Distribution by training type.

### Matches

- Number of matches.
- Wins and losses.
- Win percentage.
- Results by tournament.
- Trends over time.

### Recovery

- Sleep duration.
- HRV.
- Resting heart rate.
- Subjective fatigue.
- Recovery Score, if available.

Charts must not hide or replace the original data. Users must be able to open a table and see which records were used to produce a chart. Handle missing data explicitly; do not invent values to fill gaps.

## 12. Phase 7 — CSV import and export

**Goal:** Make data portable and prepare for future integrations.

### Import

- Upload a CSV file.
- Validate column headers.
- Validate data types.
- Validate dates.
- Detect invalid rows.
- Show a preview before saving.
- Provide a report of accepted and rejected rows.

### Export

- Export training sessions.
- Export matches.
- Export recovery records.
- Allow a date range to be selected.

Never import a file silently without showing the user what will be imported.

## 13. Phase 8 — Garmin and WHOOP integrations

Implement integrations only after manual entry, the database, and core screens work.

### WHOOP

Proposed process:

1. Read the current WHOOP API documentation.
2. Check whether a developer application can be registered.
3. Check the available OAuth scopes.
4. Implement the OAuth flow.
5. Obtain the user's consent.
6. Store tokens securely.
7. Request only the data the application needs.
8. Save the source and synchronization timestamp.
9. Handle expired tokens and API errors.

Documentation: https://developer.whoop.com/api/

### Garmin

Proposed process:

1. Review the Garmin Connect Developer Program.
2. Check whether Personal or another suitable access tier is available.
3. Check which data and historical periods are available.
4. Review access restrictions and terms of use.
5. Design the synchronization process.
6. Preserve original units and measurement timestamps.
7. Handle duplicate records and synchronization failures.

Documentation: https://developer.garmin.com/gc-developer-program/

**Important:** Free API access is not guaranteed. If the required access needs a commercial agreement or payment, do not proceed without a separate decision. Manual entry or an officially permitted CSV export remains the fallback.

## 14. Phase 9 — AI features

Add AI only after enough accurate data has accumulated.

Initial useful features:

- Weekly text summary.
- Comparison of the current week with the previous week.
- Identification of changes in training volume.
- Explanation of sleep and recovery trends.
- Detection of simple patterns.
- Preparation of questions the player may discuss with their coach.

AI output must state which data supports its conclusions and clearly say when there is not enough data.

Do not initially build an autonomous agent that prescribes training or decides whether the player is fit to compete. AI-generated interpretations must remain separate from measured data and must not be presented as medical advice.

## 15. Phase 10 — Security and production readiness

Before public release:

- Authentication and secure session management.
- HTTPS.
- Secure handling of secrets and tokens.
- Database backups.
- A tested database restoration procedure.
- Access controls for user data.
- Logging of important actions without exposing sensitive data.
- Dependency and vulnerability checks.
- Error handling.
- Automated tests.
- Privacy policy.
- User data export and deletion.
- Assessment of GDPR requirements.

Health-related and physiological data require additional protection. Do not publish the application with real personal data before security and the legal basis for processing have been reviewed.

## 16. Phase 11 — Deploy the web product

Before choosing a hosting provider, check:

- Pricing and free-tier limits.
- Sleep/cold-start and resource restrictions.
- Python backend support.
- Frontend hosting support.
- PostgreSQL availability, if required.
- Backup options.
- Domain and HTTPS support.
- Secret management.
- Data storage region and GDPR implications.

Do not assume that a free tier will remain free or provide permanent availability. Verify the provider's current terms before deployment.

## 17. Phase 12 — Mobile application and Telegram bot

This is a separate phase after the web product has been launched and evaluated.

### Mobile application

The mobile client will use the shared backend API. Before selecting a technology, compare implementation effort, publishing costs, and Android/iOS requirements.

### Telegram bot

The bot will use the shared backend API and may:

- Send reminders.
- Accept simple log entries.
- Show a short performance summary.
- Send weekly reports.
- Notify the player when synchronization is complete.

The Telegram bot must not become a separate database or duplicate the application's business logic.

---

# Part IV. Engineering standards

## 18. Code quality rules

- Use clear names for variables, functions, classes, and files.
- Keep functions focused on one responsibility.
- Avoid duplicating business logic.
- Validate incoming data on the backend.
- Never rely only on frontend validation.
- Write tests for calculations and important business rules.
- Never store secrets in source code.
- Do not add unused dependencies.
- Do not change several major parts of the application at once.
- Keep API request/response contracts explicit and documented.
- Handle loading, empty, success, and error states in the UI.
- Prefer readable code over clever or unnecessarily abstract code.

## 19. Data security

- Do not send real medical or personal data to public testing services.
- Do not commit `.env` files.
- Do not publish API keys or OAuth tokens.
- Collect and store the minimum data needed.
- Provide a way to export and delete user data.
- Do not collect another person's data without their permission.

Example `.gitignore`:

```gitignore
# Python
__pycache__/
*.py[cod]
.venv/

# Environment and secrets
.env
.env.*
!.env.example

# Local databases and user data
*.db
*.sqlite
*.sqlite3
data/imports/
data/exports/

# Frontend
node_modules/
dist/

# Editors and operating systems
.vscode/
.DS_Store
Thumbs.db
```

## 20. Medical boundaries

The application is intended for sports performance tracking and decision support, not medical diagnosis.

- HRV, resting heart rate, pulse, sleep, and Recovery Score are not diagnoses.
- Wearable-device data may be inaccurate or incomplete.
- Do not infer an injury solely from device metrics.
- Do not provide individualized medical prescriptions.
- Do not automatically decide whether a player is ready for a match.
- Do not replace a doctor, physiotherapist, dietitian, or coach.
- If the user reports concerning symptoms, advise them to contact a qualified professional.

---

# Part V. Project checkpoints

## 21. Master project checklist

### Preparation

- [x] Phase 0 — Check the computer.
- [~] Phase 1 — Install Python and VS Code.
- [x] Phase 2 — Launch the first FastAPI server.

### Product foundation

- [x] Phase 3 — Define the data model.
- [x] Phase 4 — SQLite and SQLAlchemy.
- [x] Phase 5 — React frontend.
- [x] Phase 6 — Connect frontend to backend.
- [x] Phase 7 — Training workflows.
- [x] Phase 8 — Matches and tournaments.
- [x] Phase 9 — Recovery tracking.
- [x] Phase 10 — Charts and reports.
- [x] Phase 11 — CSV import/export.

### Expansion

- [!] Phase 12 — Garmin integration. Needs approved API access.
- [!] Phase 13 — WHOOP integration. Needs a developer application.
- [~] Phase 14 — AI analytics. The weekly summary uses fixed rules; an AI model needs a separate decision.
- [~] Phase 15 — Security and testing. HTTPS, privacy policy and GDPR review remain.
- [!] Phase 16 — Deploy the web product. Needs a hosting decision.
- [ ] Phase 17 — Mobile application.
- [ ] Phase 18 — Telegram bot.

The phase numbers in this checklist are roadmap labels. The detailed sections above define the actual implementation order. Update this checklist if the roadmap is reorganized.

---

# Part VI. Working process and progress tracking

## 22. Development log

Add an entry after each development session:

```text
Date:
Phase / task:
What was implemented:
Commands executed:
Observed result:
What did not work:
Exact error (if any):
What was verified:
Tests run and results:
Known limitations:
Next small task:
```

### 2026-12-26 — Phase 0

```text
Date: 2026-12-26
Phase / task: Phase 0 — Check the computer
What was implemented: Nothing installed; read-only system checks.
Commands executed: Get-CimInstance (OS, computer system, disks), $PSVersionTable.PSVersion, python --version
Observed result: Windows 11 (25H2), 64-bit, 15.4 GB usable RAM, 35.6 GB free on C:, 326.2 GB free on D:, PowerShell 5.1.
What did not work: python --version (only the Microsoft Store shortcut is present), git (not installed).
Exact error (if any): "Python was not found; run without arguments to install from the Microsoft Store..."
What was verified: All five Phase 0 completion criteria.
Tests run and results: None; there is no code yet.
Known limitations: Python, Git and VS Code are not installed.
Next small task: Phase 1 — install Python 3.13, VS Code and Git.
```

### 2026-12-26 — Phases 1 and 2, CI

```text
Date: 2026-12-26
Phase / task: Phase 1 — initial tools; Phase 2 — first backend; CI workflow
What was implemented: backend/main.py (/, /health), 4 tests, pinned requirements, .gitignore, .github/workflows/ci.yml
Commands executed (in backend/): python -m pip install -r requirements-dev.txt; python -m pytest; python -m uvicorn main:app
Observed result: Python 3.13.17, Git 2.56.1, VS Code 1.151.1. The server starts; / and /health return the expected JSON, /docs returns 200.
What did not work: The httpx test dependency raised a deprecation warning; replaced with httpx2, as Starlette recommends.
Exact error (if any): None
What was verified: All Phase 2 criteria; ci.yml parses as valid YAML.
Tests run and results: 4 passed
Known limitations: The CI workflow has not run on GitHub yet. The Python and Pylance VS Code extensions are not installed.
Next small task: Push the branch and check CI, then Phase 3 — data model.
```

### 2026-12-26 — MVP: checklist phases 3 to 11

```text
Date: 2026-12-26
Phase / task: Data model, database, API, web interface, charts, CSV, weekly report, backup
What was implemented: Sign-in, player profile, training, matches, recovery, nutrition, dashboard, weekly report, CSV import with preview, CSV and JSON export, data deletion, backup and restore, CI for backend and frontend
Commands executed: python -m pytest; python -m alembic upgrade head; python -m alembic check; npm run build
Observed result: All commands succeeded.
What did not work: Nothing outstanding.
Exact error (if any): None
What was verified: In a browser with invented data: sign-in, wrong password, adding, editing and deleting training, rejected contradictory input, matches, recovery chart, report, CSV import, account deletion, all pages at 375 px width. The nutrition form was only tested through the API.
Tests run and results: 67 passed
Known limitations: See docs/decisions.md. The Python and Pylance VS Code extensions are not installed.
Next small task: Choose hosting, or check whether WHOOP or Garmin API access is available.
```

## 23. Communication and debugging rules

When starting a new task:

1. The developer or coding assistant explains exactly what will be done.
2. It gives one small sequence of actions.
3. It says which files will be created or changed.
4. It explains the expected result.
5. The developer runs the command or test and shares the output.
6. Only after verification should the next task begin.

If an error occurs, fix it before continuing. Do not keep following the roadmap while the current state is unknown.

## 24. Git and collaboration workflow

Use Git to preserve working milestones and make collaboration safer.

- Initialize Git in the project root.
- Commit the initial README and `.gitignore`.
- Never commit `.env`, local databases, exports, or personal athlete data.
- Make small commits with descriptive messages after verified milestones.
- Before a significant change, ensure the current working state is committed or otherwise backed up.
- Review Claude's diff before accepting changes.
- Do not overwrite another developer's work without checking the changes first.
- Keep `main` in a working state. Use a separate feature branch for larger features when practical.

Example commit messages:

```text
chore: initialize project structure
feat: add training session model
feat: create training session API
feat: add training form
test: cover session load calculation
fix: validate match set scores
```

## 25. Definition of done

A task is complete only when all relevant conditions are met:

- [ ] The implementation matches the requirement.
- [ ] The application starts or builds successfully.
- [ ] Relevant automated tests pass.
- [ ] The main user workflow has been manually checked.
- [ ] Invalid input and error states have been considered.
- [ ] No secrets or real personal data were added to Git.
- [ ] Documentation and this README are updated where necessary.
- [ ] Known limitations are recorded.

For a task that cannot yet be tested end-to-end, mark it as in progress rather than complete and explain what is blocking verification.

---

# Current starting point

**The MVP from section 1.2 is implemented (checklist phases 2 to 11). In Phase 1, only the two VS Code extensions remain. The next steps need decisions: hosting, device API access, and whether to use an AI model.**

Results of each step are in the development log (section 22).

**The first project rule: check first, install second, run third, verify fourth, and only then move forward.**
