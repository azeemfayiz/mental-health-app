import nltk
import os

nltk_data_path = os.path.join(os.getcwd(), "nltk_data")
os.makedirs(nltk_data_path, exist_ok=True)
nltk.data.path.append(nltk_data_path)

nltk.download('stopwords', download_dir=nltk_data_path)
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from model import predict_mental_health
import os
from werkzeug.security import generate_password_hash, check_password_hash
import nltk
nltk.download('stopwords')



app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")
app.secret_key = "mentalhealthkey"

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


# DATABASE
def init_db():
    conn = sqlite3.connect(DB_PATH)

    c = conn.cursor()

    # users table
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # assessments table
    c.execute("""
    CREATE TABLE IF NOT EXISTS assessments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        text TEXT,
        result TEXT,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# HOME
@app.route("/")
def home():
    return render_template("home.html")

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        # check if username already exists
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        existing_user = c.fetchone()

        if existing_user:
            conn.close()
            return "Username already exists! Try another."

        # insert new user
        c.execute("INSERT INTO users (username,password) VALUES (?,?)",
                  (username, hashed_password))
        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        # fetch user
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        # user[2] = stored hashed password
        if user and check_password_hash(user[2], password):
            session["user"] = username
            return redirect(url_for("assessment"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)


# ASSESSMENT PAGE
@app.route("/assessment", methods=["GET", "POST"])
def assessment():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        text = request.form["journal"]
        result = predict_mental_health(text)

        # suggestions
        advice = {
            "Normal": "You seem mentally well. Maintain a healthy routine, exercise and good sleep.",
            "Stress": "Try short breaks, breathing exercises and time management techniques.",
            "Anxiety": "Practice meditation, avoid overthinking and talk with friends or family.",
            "Depression": "You may be experiencing depressive symptoms. Consider talking to a trusted person or a mental health professional."
        }

        message = advice.get(result)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO assessments (username,text,result) VALUES (?,?,?)",
                  (session["user"], text, result))
        conn.commit()
        conn.close()

        return render_template("result.html", result=result, message=message)

    return render_template("assessment.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB_PATH)

    c = conn.cursor()
    c.execute("SELECT date,result FROM assessments WHERE username=? ORDER BY date",
              (session["user"],))
    data = c.fetchall()
    conn.close()

    dates = [row[0] for row in data]
    results = [row[1] for row in data]

    # Convert text label to numeric value for graph
    score_map = {
        "Normal": 1,
        "Stress": 2,
        "Anxiety": 3,
        "Depression": 4
    }

    scores = [score_map.get(r,1) for r in results]

    return render_template("dashboard.html",
                           dates=dates,
                           scores=scores,
                           history=data)

# LOGOUT
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

# ---------------- ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            error = "Invalid admin credentials"

    return render_template("admin_login.html", error=error)

# ---------------- ADMIN DASHBOARD ----------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # fetch all users
    c.execute("SELECT username FROM users")
    users = c.fetchall()

    # fetch all assessments
    c.execute("SELECT username, text, result, date FROM assessments ORDER BY date DESC")
    records = c.fetchall()

    conn.close()

    return render_template("admin_dashboard.html", users=users, records=records)

# ---------------- ADMIN LOGOUT ----------------
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)

