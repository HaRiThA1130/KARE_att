# PresencePro Demo App

Flask demo of the attendance flow plus a standalone marketing landing page.

## Run the Flask app

```bash
pip install flask
python app.py
# open http://127.0.0.1:5000
```

Routes:
- `/` Home (steps, quick links)
- `/settings` Set server URL (e.g., 10.12.45.68:5000) and read Wi‑Fi guidance
- `/settings` now performs a lightweight HTTP ping to validate reachability (2s timeout; adds http:// if missing)
- `/register` Enroll (name, email, password, registration number)
- `/login` Login with email/password
- `/attendance` Lookup reg. number, then face verification (simulated) to mark attendance (records timestamp + IP)
- `/dashboard` Faculty view showing live attendance table

Data files created automatically:
- `users.csv`: Name, RegNo, Email, Password (demo only)
- `attendance.csv`: Name, RegNo, Date, Time, Method, IP

## Run the static landing page (optional)

```bash
python -m http.server 8000
# open http://localhost:8000/index.html
```

`index.html` now presents the KARE attendance marketing page with:
- Hero with “Mark Attendance” + “Login Portal” CTAs
- About KARE Attendance
- 5-step “How it works” timeline (network validation → enrollment → login → face verification → confirmation)
- Security/validation (subnet/Wi‑Fi, face verification, login auth, date checks, server recording, audit trail)
- Student experience + Transparency & Fair attendance
- Faculty dashboard preview (reg no, method, IP, time)
- KARE-only deployment note
- Support/contact cards and closing CTA

## Notes
- Face verification and ping are simulated placeholders for demo purposes.
- Server URL is stored in session only; replace with real backend calls as needed.
