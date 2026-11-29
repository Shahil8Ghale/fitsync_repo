# FitSync Routine & Workout Planner (Working Prototype)

**Course:** CS 2450-01 (Software Engineering, Fall 2026)  
**Team:** Team FitSync (Shahil Ghale)  

FitSync helps busy students and working professionals schedule muscle-balanced workout routines around their daily commitments without scheduling conflicts.

## Repository Structure (Matches Assignment 3 Development View)
```text
fitsync_repo/
├── web_ui/              # WebUI component (Flask routes & dashboard interface)
├── schedule_service/    # ScheduleService component (ScheduleManager, WorkoutSession)
├── routine_generator/   # RoutineGenerator component (RoutineTemplate, Exercise)
├── data_repository/     # DataRepository component (User, CalendarEvent, SQLite persistence)
├── external_gateway/    # ExternalCalendarGateway component (.ics import & API stub)
├── docs/                # Assignment 1–3 SRS, UML, and System Design documents
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment variable template
└── .gitignore           # Files excluded from version control
```

## Exact Steps to Run the App

1. **Clone the repository and enter the project folder:**
   ```bash
   git clone <YOUR_GITHUB_REPO_URL>
   cd fitsync_repo
   ```

2. **Create and activate a Python virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the FitSync application:**
   ```bash
   python main.py
   ```

5. **Open FitSync in your browser:**
   Visit `http://127.0.0.1:5000`

## Testing the Core Use Case ("Schedule Workout Routine Without Conflicts")
The app automatically seeds a sample student schedule for today and tomorrow (e.g., *CS 2450 Software Engineering* from 09:00–10:15 and *Campus Work Shift* from 14:00–16:00).

- **Main Flow (No Conflict):** Select a workout template (e.g., *3-Day Full Body Split*), choose an open time such as **17:00** today, and click **Schedule Routine**. The session is verified, saved, and shown on the dashboard.
- **Exception Flow (Scheduling Conflict):** Select a workout template and choose a busy time such as **09:30** today. FitSync catches the overlap without crashing, explains which event caused the conflict, and suggests the nearest conflict-free slot with **Accept Alternate Time** and **Cancel** buttons.
- **Optional `.ics` Import (FR-1.5):** Upload `sample_classes.ics` in the Calendar Import section to add events automatically.
