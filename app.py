# FILE: app.py

from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import csv
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# DATABASE

def init_db():

    conn = sqlite3.connect(r"C:\Users\Christine Pamittan\Desktop\Project\Synergy\database.db")
    c = conn.cursor()

    # USERS TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    # TASKS TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        due_date TEXT,
        priority TEXT,
        completed INTEGER DEFAULT 0,
        study_time INTEGER DEFAULT 0,
        user_id INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# REGISTER

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        INSERT INTO users(username, password)
        VALUES(?, ?)
        """, (username, password))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# LOGIN

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])

def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        SELECT * FROM users
        WHERE username=? AND password=?
        """, (username, password))

        user = c.fetchone()

        conn.close()

        if user:

            session["user_id"] = user[0]
            session["username"] = user[1]

            return redirect("/dashboard")

    return render_template("login.html")

# DASHBOARD

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    conn = sqlite3.connect(r"C:\Users\Christine Pamittan\Desktop\Project\Synergy\database.db")
    c = conn.cursor()

    # ADD TASK
    if request.method == "POST":

        title = request.form["title"]
        due_date = request.form["due_date"]
        priority = request.form["priority"]

        c.execute("""
        INSERT INTO tasks(title, due_date, priority, user_id)
        VALUES(?, ?, ?, ?)
        """, (
            title,
            due_date,
            priority,
            session["user_id"]
        ))

        conn.commit()

    # GET TASKS
    c.execute("""
    SELECT * FROM tasks
    WHERE user_id=?
    """, (session["user_id"],))

    tasks = c.fetchall()

    # OVERDUE CHECK
    today = datetime.today().strftime('%Y-%m-%d')

    overdue_count = 0

    for task in tasks:

        if task[2] < today and task[4] == 0:
            overdue_count += 1

    conn.close()

    return render_template(
        "dashboard.html",
        tasks=tasks,
        username=session["username"],
        overdue_count=overdue_count
    )


# COMPLETE TASK

@app.route("/complete/<int:task_id>")
def complete(task_id):

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    UPDATE tasks
    SET completed=1
    WHERE id=?
    """, (task_id,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# DELETE TASK

@app.route("/delete/<int:task_id>")
def delete(task_id):

    conn = sqlite3.connect(r"C:\Users\Christine Pamittan\Desktop\Project\Synergy\database.db")
    c = conn.cursor()

    c.execute("""
    DELETE FROM tasks
    WHERE id=?
    """, (task_id,))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# EDIT TASK

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):

    conn = sqlite3.connect(r"C:\Users\Christine Pamittan\Desktop\Project\Synergy\database.db")
    c = conn.cursor()

    if request.method == "POST":

        title = request.form["title"]
        due_date = request.form["due_date"]
        priority = request.form["priority"]

        c.execute("""
        UPDATE tasks
        SET title=?, due_date=?, priority=?
        WHERE id=?
        """, (
            title,
            due_date,
            priority,
            task_id
        ))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    c.execute("""
    SELECT * FROM tasks
    WHERE id=?
    """, (task_id,))

    task = c.fetchone()

    conn.close()

    return render_template(
        "edit.html",
        task=task
    )


# CSV EXPORT

@app.route("/export")

def export_csv():

    conn = sqlite3.connect(r"C:\Users\Christine Pamittan\Desktop\Project\Synergy\database.db")
    c = conn.cursor()

    c.execute("""
    SELECT title, due_date, priority, completed
    FROM tasks
    WHERE user_id=?
    """, (session["user_id"],))

    tasks = c.fetchall()

    conn.close()

    filename = "tasks.csv"

    with open(filename, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Task",
            "Due Date",
            "Priority",
            "Completed"
        ])

        for task in tasks:

            writer.writerow(task)

    return send_file(
        filename,
        as_attachment=True
    )



# LOGOUT

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# RUN APP

if __name__ == "__main__":
    app.run(debug=True)