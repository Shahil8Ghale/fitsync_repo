from datetime import datetime
from flask import Flask, redirect, render_template_string, request, url_for
from data_repository import CalendarEvent, DataRepository, User
from external_gateway import ExternalCalendarGateway
from routine_generator import get_default_templates
from schedule_service import ScheduleManager

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FitSync – Routine & Workout Planner</title>
  <style>
    :root {
      --bg: #f4f6fb;
      --card: #ffffff;
      --primary: #2563eb;
      --primary-dark: #1d4ed8;
      --text: #1e293b;
      --muted: #64748b;
      --border: #e2e8f0;
      --success-bg: #ecfdf5;
      --success-border: #10b981;
      --success-text: #065f46;
      --error-bg: #fef2f2;
      --error-border: #ef4444;
      --error-text: #991b1b;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    header {
      background: #0f172a;
      color: #ffffff;
      padding: 18px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    header h1 { margin: 0; font-size: 1.35rem; }
    header span { color: #94a3b8; font-size: 0.9rem; }
    .container {
      max-width: 1120px;
      margin: 24px auto;
      padding: 0 20px 40px;
    }
    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 14px;
      margin-bottom: 20px;
    }
    .stat-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
    }
    .stat-label { font-size: 0.82rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .stat-value { font-size: 1.55rem; font-weight: 700; margin-top: 4px; color: var(--primary-dark); }
    .alert {
      border-radius: 10px;
      padding: 16px 18px;
      margin-bottom: 20px;
      border-left: 5px solid;
    }
    .alert-success {
      background: var(--success-bg);
      border-color: var(--success-border);
      color: var(--success-text);
    }
    .alert-error {
      background: var(--error-bg);
      border-color: var(--error-border);
      color: var(--error-text);
    }
    .alert-actions {
      margin-top: 12px;
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }
    .grid {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 20px;
    }
    @media (max-width: 860px) {
      .grid { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }
    .card h2 {
      margin: 0 0 12px;
      font-size: 1.15rem;
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
    }
    label {
      display: block;
      font-weight: 600;
      font-size: 0.9rem;
      margin: 10px 0 4px;
    }
    input, select {
      width: 100%;
      padding: 9px 11px;
      border: 1px solid #cbd5e1;
      border-radius: 7px;
      font-size: 0.95rem;
      background: #fff;
    }
    .row-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }
    button, .btn {
      display: inline-block;
      padding: 9px 16px;
      border-radius: 7px;
      border: none;
      font-size: 0.92rem;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
    }
    .btn-primary { background: var(--primary); color: #fff; margin-top: 14px; }
    .btn-primary:hover { background: var(--primary-dark); }
    .btn-success { background: #059669; color: #fff; }
    .btn-success:hover { background: #047857; }
    .btn-secondary { background: #e2e8f0; color: #1e293b; }
    .btn-danger { background: #fee2e2; color: #b91c1c; padding: 5px 10px; font-size: 0.82rem; }
    .btn-sm { padding: 5px 10px; font-size: 0.82rem; }
    .item-list { list-style: none; padding: 0; margin: 0; }
    .item-list li {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      padding: 10px 0;
      border-bottom: 1px solid var(--border);
    }
    .item-list li:last-child { border-bottom: none; }
    .badge {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 600;
      background: #dbeafe;
      color: #1e40af;
      margin-right: 4px;
      margin-top: 4px;
    }
    .badge-done { background: #d1fae5; color: #065f46; }
    .badge-planned { background: #fef3c7; color: #92400e; }
    .muted { color: var(--muted); font-size: 0.86rem; }
    .hint {
      background: #f8fafc;
      border: 1px dashed #cbd5e1;
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 0.86rem;
      color: #475569;
      margin-bottom: 12px;
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>FitSync Routine & Workout Planner</h1>
      <span>CS 2450 Working Prototype &bull; Core Use Case: Schedule Workout Routine Without Conflicts</span>
    </div>
    <div>
      <span>Signed in as <strong>{{ user.name }}</strong> ({{ user.email }})</span>
    </div>
  </header>

  <div class="container">
    <div class="stats">
      <div class="stat-card">
        <div class="stat-label">Calendar Commitments</div>
        <div class="stat-value">{{ events|length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Planned Workouts</div>
        <div class="stat-value">{{ sessions|length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Completed Workouts</div>
        <div class="stat-value">{{ completed_count }} / {{ sessions|length }}</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Muscle Groups Covered</div>
        <div class="stat-value">5 / 5</div>
      </div>
    </div>

    {% if feedback %}
      <div class="alert {{ 'alert-success' if feedback.success else 'alert-error' }}">
        <strong>{{ 'Confirmed:' if feedback.success else 'Exception Flow – Conflict Detected:' }}</strong>
        {{ feedback.message }}
        {% if feedback.elapsed_ms is defined %}
          <div class="muted" style="margin-top:4px;">
            Conflict check completed in {{ feedback.elapsed_ms }} ms (NFR-1 target: &lt; 1500 ms).
          </div>
        {% endif %}

        {% if not feedback.success and feedback.suggested_time %}
          <div class="alert-actions">
            <form method="POST" action="{{ url_for('schedule_routine') }}" style="margin:0;">
              <input type="hidden" name="template_name" value="{{ feedback.template_name }}" />
              <input type="hidden" name="workout_date" value="{{ feedback.suggested_time.strftime('%Y-%m-%d') }}" />
              <input type="hidden" name="workout_time" value="{{ feedback.suggested_time.strftime('%H:%M') }}" />
              <button type="submit" class="btn-success">
                Accept Alternate Time ({{ feedback.suggested_time.strftime('%b %d, %I:%M %p') }})
              </button>
            </form>
            <a href="{{ url_for('index') }}" class="btn btn-secondary">Cancel</a>
          </div>
        {% endif %}
      </div>
    {% endif %}

    <div class="grid">
      <div>
        <div class="card">
          <h2>Schedule Workout Routine (Core Use Case)</h2>
          <div class="hint">
            <strong>Quick Test Guide:</strong> Try scheduling at <strong>17:00</strong> today for the conflict-free Main Flow,
            or <strong>09:30</strong> today (during <em>CS 2450 Software Engineering</em>) to trigger the Exception Flow and alternate slot suggestion.
          </div>
          <form method="POST" action="{{ url_for('schedule_routine') }}">
            <label for="template_name">1. Select Workout Template</label>
            <select id="template_name" name="template_name" required>
              {% for name, tpl in templates.items() %}
                <option value="{{ name }}" {% if selected_template == name %}selected{% endif %}>
                  {{ name }} ({{ tpl.difficulty }} &bull; {{ tpl.duration_minutes }} min)
                </option>
              {% endfor %}
            </select>

            <div class="row-2">
              <div>
                <label for="workout_date">2. Desired Date</label>
                <input id="workout_date" name="workout_date" type="date" value="{{ default_date }}" required />
              </div>
              <div>
                <label for="workout_time">3. Desired Start Time</label>
                <input id="workout_time" name="workout_time" type="time" value="{{ default_time }}" required />
              </div>
            </div>

            <button type="submit" class="btn-primary">Check Conflicts &amp; Schedule Routine</button>
          </form>
        </div>

        <div class="card">
          <h2>Scheduled Workout Sessions (FR-4 &amp; FR-5)</h2>
          {% if sessions %}
            <ul class="item-list">
              {% for s in sessions %}
                <li>
                  <div>
                    <strong>{{ s.template_name }}</strong>
                    <span class="badge {{ 'badge-done' if s.isCompleted else 'badge-planned' }}">
                      {{ 'Completed' if s.isCompleted else 'Scheduled' }}
                    </span>
                    <div class="muted">
                      {{ s.scheduledTime.strftime('%a, %b %d • %I:%M %p') }} – {{ s.endTime.strftime('%I:%M %p') }}
                      ({{ s.duration_minutes }} min)
                    </div>
                  </div>
                  <div style="display:flex; gap:6px;">
                    {% if not s.isCompleted %}
                      <form method="POST" action="{{ url_for('complete_session', session_id=s.id) }}" style="margin:0;">
                        <button type="submit" class="btn-success btn-sm">Complete Workout</button>
                      </form>
                    {% endif %}
                    <form method="POST" action="{{ url_for('delete_session', session_id=s.id) }}" style="margin:0;">
                      <button type="submit" class="btn-danger">Remove</button>
                    </form>
                  </div>
                </li>
              {% endfor %}
            </ul>
          {% else %}
            <p class="muted">No workouts scheduled yet. Use the form above to schedule your first conflict-free session.</p>
          {% endif %}
        </div>

        <div class="card">
          <h2>Muscle-Balanced Template Breakdown (FR-3)</h2>
          {% for name, tpl in templates.items() %}
            <div style="margin-bottom:14px;">
              <strong>{{ name }}</strong> <span class="muted">({{ tpl.difficulty }}, {{ tpl.duration_minutes }} min)</span>
              <div>
                {% for group in tpl.get_muscle_groups() %}
                  <span class="badge">{{ group }}</span>
                {% endfor %}
              </div>
              <div class="muted" style="margin-top:4px;">
                {% for ex in tpl.exercises %}
                  {{ ex.name }} ({{ ex.sets }}x{{ ex.reps }}){% if not loop.last %} &bull; {% endif %}
                {% endfor %}
              </div>
            </div>
          {% endfor %}
        </div>
      </div>

      <div>
        <div class="card">
          <h2>Daily Calendar Commitments (FR-1)</h2>
          {% if events %}
            <ul class="item-list">
              {% for ev in events %}
                <li>
                  <div>
                    <strong>{{ ev.title }}</strong>
                    <div class="muted">
                      {{ ev.getStartTime().strftime('%a, %b %d • %I:%M %p') }} – {{ ev.getEndTime().strftime('%I:%M %p') }}
                      ({{ ev.getDuration() }} min)
                    </div>
                  </div>
                  <form method="POST" action="{{ url_for('delete_event', event_id=ev.id) }}" style="margin:0;">
                    <button type="submit" class="btn-danger">Delete</button>
                  </form>
                </li>
              {% endfor %}
            </ul>
          {% else %}
            <p class="muted">No commitments recorded.</p>
          {% endif %}
        </div>

        <div class="card">
          <h2>Add Commitment Manually (FR-1)</h2>
          <form method="POST" action="{{ url_for('add_event') }}">
            <label for="event_title">Event Title</label>
            <input id="event_title" name="event_title" type="text" placeholder="e.g., Biology Lecture" required />

            <label for="event_date">Date</label>
            <input id="event_date" name="event_date" type="date" value="{{ default_date }}" required />

            <div class="row-2">
              <div>
                <label for="start_time">Start Time</label>
                <input id="start_time" name="start_time" type="time" value="12:00" required />
              </div>
              <div>
                <label for="end_time">End Time</label>
                <input id="end_time" name="end_time" type="time" value="13:00" required />
              </div>
            </div>

            <button type="submit" class="btn-primary">Add Calendar Event</button>
          </form>
        </div>

        <div class="card">
          <h2>Import External Calendar (.ics) (FR-1.5)</h2>
          <p class="muted" style="margin-top:0;">
            Upload an <code>.ics</code> file (such as <code>sample_classes.ics</code> in this repo) to import busy commitments automatically.
          </p>
          <form method="POST" action="{{ url_for('import_ics') }}" enctype="multipart/form-data">
            <input type="file" name="ics_file" accept=".ics" required />
            <button type="submit" class="btn-primary">Import .ics File</button>
          </form>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
'''


def create_app() -> Flask:
    app = Flask(__name__)

    repository = DataRepository()
    schedule_manager = ScheduleManager(repository)
    gateway = ExternalCalendarGateway()
    templates = get_default_templates()
    demo_user = User(name="Shahil Ghale", email="shahil@fitsync.edu")

    def render_dashboard(feedback=None, selected_template="3-Day Full Body Split", default_date=None, default_time="17:00"):
        events = repository.get_all_events()
        sessions = repository.get_all_workout_sessions()
        completed_count = sum(1 for s in sessions if s.isCompleted)
        return render_template_string(
            HTML_TEMPLATE,
            user=demo_user,
            events=events,
            sessions=sessions,
            completed_count=completed_count,
            templates=templates,
            feedback=feedback,
            selected_template=selected_template,
            default_date=default_date or datetime.now().strftime("%Y-%m-%d"),
            default_time=default_time,
        )

    @app.route("/", methods=["GET"])
    def index():
        return render_dashboard()

    @app.route("/schedule", methods=["POST"])
    def schedule_routine():
        template_name = request.form.get("template_name", "3-Day Full Body Split")
        workout_date = request.form.get("workout_date", "")
        workout_time = request.form.get("workout_time", "")

        template = templates.get(template_name)
        if template is None:
            return render_dashboard(
                feedback={"success": False, "message": "Selected workout template was not found."}
            )

        try:
            requested_dt = datetime.strptime(f"{workout_date} {workout_time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return render_dashboard(
                feedback={"success": False, "message": "Please enter a valid date and time."}
            )

        result = schedule_manager.scheduleRoutine(template, requested_dt)
        result["template_name"] = template_name
        return render_dashboard(
            feedback=result,
            selected_template=template_name,
            default_date=workout_date,
            default_time=workout_time,
        )

    @app.route("/events/add", methods=["POST"])
    def add_event():
        title = request.form.get("event_title", "").strip()
        event_date = request.form.get("event_date", "")
        start_time = request.form.get("start_time", "")
        end_time = request.form.get("end_time", "")

        try:
            start_dt = datetime.strptime(f"{event_date} {start_time}", "%Y-%m-%d %H:%M")
            end_dt = datetime.strptime(f"{event_date} {end_time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return render_dashboard(
                feedback={"success": False, "message": "Invalid event date or time format."}
            )

        if not title or end_dt <= start_dt:
            return render_dashboard(
                feedback={"success": False, "message": "Event must have a title and an end time after its start time."}
            )

        repository.add_event(CalendarEvent(title=title, startTime=start_dt, endTime=end_dt))
        return render_dashboard(
            feedback={"success": True, "message": f"Added calendar commitment '{title}'."}
        )

    @app.route("/events/delete/<int:event_id>", methods=["POST"])
    def delete_event(event_id: int):
        repository.delete_event(event_id)
        return redirect(url_for("index"))

    @app.route("/events/import", methods=["POST"])
    def import_ics():
        uploaded = request.files.get("ics_file")
        if not uploaded or not uploaded.filename:
            return render_dashboard(
                feedback={"success": False, "message": "Please choose a valid .ics file to import."}
            )

        content = uploaded.read().decode("utf-8", errors="ignore")
        imported_events = demo_user.importCalendar(gateway, content)
        for ev in imported_events:
            repository.add_event(ev)

        if not imported_events:
            return render_dashboard(
                feedback={"success": False, "message": "No valid calendar events were found in that .ics file."}
            )

        return render_dashboard(
            feedback={
                "success": True,
                "message": f"Imported {len(imported_events)} calendar event(s) from '{uploaded.filename}'.",
            }
        )

    @app.route("/sessions/complete/<int:session_id>", methods=["POST"])
    def complete_session(session_id: int):
        repository.mark_session_completed(session_id)
        return redirect(url_for("index"))

    @app.route("/sessions/delete/<int:session_id>", methods=["POST"])
    def delete_session(session_id: int):
        repository.delete_workout_session(session_id)
        return redirect(url_for("index"))

    return app
