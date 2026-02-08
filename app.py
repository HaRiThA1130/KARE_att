
from flask import Flask, render_template, request, redirect, url_for, flash, session
import csv
import os
from datetime import datetime
from urllib import request as urlrequest
from urllib.parse import urlparse

app = Flask(__name__)
app.secret_key = "secret123"  # Demo secret; replace in production

ATT_FILE = "attendance.csv"
USERS_FILE = "users.csv"


def ensure_files():
    """Ensure data files exist with the right headers."""
    if not os.path.exists(ATT_FILE):
        with open(ATT_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "RegNo", "Date", "Time", "Method", "IP"])
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "RegNo", "Email", "Password"])


ensure_files()


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def append_csv(path, row):
    with open(path, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)


def find_user_by_email(email):
    for row in read_csv(USERS_FILE):
        if row.get("Email") == email:
            return row
    return None


def find_user_by_reg(reg):
    for row in read_csv(USERS_FILE):
        if row.get("RegNo") == reg:
            return row
    return None

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/settings", methods=["GET", "POST"])
def settings():
    server_url = session.get("server_url")
    ping_result = None

    if request.method == "POST":
        server_url = request.form.get("server_url", "").strip()
        session["server_url"] = server_url
        ping_result = ping_server(server_url)
        flash("Server URL saved for this session.")

    return render_template("settings.html", server_url=server_url, ping_result=ping_result)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        reg = request.form["reg"]
        email = request.form["email"]
        password = request.form["password"]
        
        if find_user_by_email(email):
            flash("Email already registered. Please login.")
            return redirect(url_for("login"))

        append_csv(USERS_FILE, [name, reg, email, password])
        flash("Registered successfully. Please login.")
        return redirect(url_for("login"))
        
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        user = find_user_by_email(email)
        if not user or user.get("Password") != password:
            flash("Invalid credentials")
            return redirect(url_for("login"))

        session["user_email"] = email
        flash("Logged in.")
        return redirect(url_for("attendance"))
    return render_template("login.html")

@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    server_url = session.get("server_url")
    recent = list(reversed(read_csv(ATT_FILE)))[:5]
    today = datetime.now().strftime("%Y-%m-%d")

    if request.method == "POST":
        step = request.form.get("step", "lookup")

        if step == "lookup":
            reg = request.form.get("reg", "").strip()
            user = find_user_by_reg(reg)
            if not user:
                flash("Enrollment not found. Please register first.")
                return redirect(url_for("register"))

            return render_template(
                "attendance.html",
                stage="verify",
                found_user=user,
                server_url=server_url,
                today=today,
                recent=recent,
            )

        if step == "verify":
            reg = request.form.get("reg", "").strip()
            name = request.form.get("name", "").strip()
            user = find_user_by_reg(reg)
            if not user:
                flash("Enrollment not found. Please register.")
                return redirect(url_for("register"))

            now = datetime.now()
            date = now.strftime("%Y-%m-%d")
            time = now.strftime("%H:%M:%S")
            ip = request.remote_addr or "unknown"
            method = "Face (simulated)"

            append_csv(ATT_FILE, [name or user.get("Name"), reg, date, time, method, ip])
            flash("Attendance marked successfully.")
            return redirect(url_for("attendance"))

    return render_template("attendance.html", stage="lookup", server_url=server_url, today=today, recent=recent)


@app.route("/dashboard")
def dashboard():
    rows = list(reversed(read_csv(ATT_FILE)))
    return render_template("dashboard.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True)


def normalize_url(url: str) -> str:
    if not url:
        return ""
    parsed = urlparse(url if "//" in url else f"//{url}", scheme="http")
    if not parsed.scheme:
        parsed = parsed._replace(scheme="http")
    return parsed.geturl()


def ping_server(url: str) -> str:
    url = normalize_url(url)
    if not url:
        return "No URL provided."
    try:
        with urlrequest.urlopen(url, timeout=2) as resp:
            return f"Reachable ({resp.status})"
    except Exception as exc:  # noqa: BLE001
        return f"Ping failed: {exc}"
