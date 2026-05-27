import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "gizli_key_123"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# -------------------
# TEK KULLANICI
# -------------------
KULLANICI = "sevgilim"
SIFRE = "1234"

# -------------------
# DB OLUŞTUR
# -------------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        image TEXT,
        note TEXT,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# -------------------
# LOGIN
# -------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == KULLANICI and password == SIFRE:
            session["user"] = username
            return redirect("/")
        else:
            return "Hatalı giriş!"

    return render_template("login.html")

# -------------------
# LOGOUT
# -------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# -------------------
# ANA SAYFA (FEED)
# -------------------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM posts ORDER BY id DESC")
    posts = c.fetchall()

    conn.close()

    return render_template("index.html", user=session["user"], posts=posts)

# -------------------
# UPLOAD
# -------------------
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files["photo"]
        note = request.form["note"]

        if file:
            filename = secure_filename(file.filename)
            path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(path)

            conn = sqlite3.connect("database.db")
            c = conn.cursor()

            c.execute("""
                INSERT INTO posts (username, image, note, date)
                VALUES (?, ?, ?, ?)
            """, (
                session["user"],
                filename,
                note,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))

            conn.commit()
            conn.close()

            return redirect("/")

    return render_template("upload.html")

# -------------------
# DELETE (SİLME)
# -------------------
@app.route("/delete/<int:post_id>")
def delete(post_id):
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT username, image FROM posts WHERE id=?", (post_id,))
    post = c.fetchone()

    if post and post[0] == session["user"]:
        c.execute("DELETE FROM posts WHERE id=?", (post_id,))

        file_path = os.path.join("static/uploads", post[1])
        if os.path.exists(file_path):
            os.remove(file_path)

        conn.commit()

    conn.close()
    return redirect("/")

# -------------------
# RUN
# -------------------
if __name__ == "__main__":
    app.run(debug=True)
    import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)