from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import random

app = Flask(__name__)
CORS(app)

DB_NAME = "database.db"


# -------------------------------
# DATABASE HELPERS
# -------------------------------
def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # USERS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            domain TEXT
        )
    """)

    # PROJECTS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            description TEXT,
            is_taken INTEGER DEFAULT 0
        )
    """)

    # TEAMS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            leader_id INTEGER,
            mentor_id INTEGER
        )
    """)

    # TEAM MEMBERS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS team_members (
            team_id INTEGER,
            user_id INTEGER
        )
    """)

    conn.commit()
    conn.close()


create_tables()


# -------------------------------
# HOME
# -------------------------------
@app.route("/")
def home():
    return jsonify({"message": "Project Management System Backend Running 🚀"})


# -------------------------------
# REGISTER
# -------------------------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")
    domain = data.get("domain")  # optional (used for mentors)

    if not email or not password or not role:
        return jsonify({"success": False, "message": "All fields required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (email, password, role, domain) VALUES (?, ?, ?, ?)",
            (email, password, role, domain)
        )
        conn.commit()
    except Exception:
        conn.close()
        return jsonify({"success": False, "message": "User already exists"}), 409

    conn.close()
    return jsonify({"success": True, "message": "Registration successful"})


# -------------------------------
# LOGIN
# -------------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email=? AND password=? AND role=?",
        (email, password, role)
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        return jsonify({
            "success": True,
            "user_id": user[0],
            "role": role
        })

    return jsonify({"success": False, "message": "Invalid credentials"}), 401


# -------------------------------
# ADMIN: CREATE PROJECT
# -------------------------------
@app.route("/admin/create-project", methods=["POST"])
def create_project():
    data = request.get_json()
    title = data.get("title")
    domain = data.get("domain")
    description = data.get("description")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO projects (title, domain, description) VALUES (?, ?, ?)",
        (title, domain, description)
    )

    conn.commit()
    conn.close()

    return jsonify({"success": True, "message": "Project created"})


# -------------------------------
# STUDENT: VIEW AVAILABLE PROJECTS
# -------------------------------
@app.route("/student/projects", methods=["GET"])
def available_projects():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, title, domain, description FROM projects WHERE is_taken = 0"
    )
    projects = cursor.fetchall()
    conn.close()

    return jsonify(projects)


# -------------------------------
# STUDENT: SELECT PROJECT (LOCK)
# -------------------------------
@app.route("/student/select-project", methods=["POST"])
def select_project():
    data = request.get_json()
    project_id = data.get("project_id")
    student_id = data.get("student_id")

    conn = get_connection()
    cursor = conn.cursor()

    # 1️⃣ Lock project
    cursor.execute(
        "UPDATE projects SET is_taken = 1 WHERE id = ?",
        (project_id,)
    )

    # 2️⃣ Create team
    cursor.execute(
        "INSERT INTO teams (project_id) VALUES (?)",
        (project_id,)
    )
    team_id = cursor.lastrowid

    # 3️⃣ Add student to team
    cursor.execute(
        "INSERT INTO team_members (team_id, user_id) VALUES (?, ?)",
        (team_id, student_id)
    )

    # 4️⃣ Assign RANDOM LEADER
    cursor.execute(
        "UPDATE teams SET leader_id = ? WHERE id = ?",
        (student_id, team_id)
    )

    # 5️⃣ Get project domain
    cursor.execute(
        "SELECT domain FROM projects WHERE id = ?",
        (project_id,)
    )
    project_domain = cursor.fetchone()[0]

    # 6️⃣ Find mentors with same domain
    cursor.execute(
        "SELECT id FROM users WHERE role = 'Mentor' AND domain = ?",
        (project_domain,)
    )
    mentors = cursor.fetchall()

    # 7️⃣ Assign mentor randomly (if exists)
    if mentors:
        mentor_id = random.choice(mentors)[0]
        cursor.execute(
            "UPDATE teams SET mentor_id = ? WHERE id = ?",
            (mentor_id, team_id)
        )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Project selected, leader & mentor assigned",
        "team_id": team_id
    })



# -------------------------------
# RANDOM LEADER ASSIGNMENT
# -------------------------------
def assign_leader(team_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id FROM team_members WHERE team_id=?",
        (team_id,)
    )
    members = cursor.fetchall()

    leader_id = random.choice(members)[0]

    cursor.execute(
        "UPDATE teams SET leader_id=? WHERE id=?",
        (leader_id, team_id)
    )

    conn.commit()
    conn.close()


# -------------------------------
# AUTO MENTOR ASSIGNMENT BY DOMAIN
# -------------------------------
def assign_mentor(project_id, team_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT domain FROM projects WHERE id=?",
        (project_id,)
    )
    domain = cursor.fetchone()[0]

    cursor.execute(
        "SELECT id FROM users WHERE role='Mentor' AND domain=?",
        (domain,)
    )
    mentors = cursor.fetchall()

    if mentors:
        mentor_id = random.choice(mentors)[0]
        cursor.execute(
            "UPDATE teams SET mentor_id=? WHERE id=?",
            (mentor_id, team_id)
        )

    conn.commit()
    conn.close()


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
