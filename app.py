from flask import Flask, render_template, request, redirect, url_for, session, send_file
from PIL import Image
import sqlite3, os

app = Flask(__name__)
app.secret_key = "secret123"
UPLOAD_FOLDER = "uploads"
DB = "users.db"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize database
def init_db():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT)""")
    # Default admin account
    cur.execute("INSERT OR IGNORE INTO users(username,password,role) VALUES('admin','admin','admin')")
    con.commit()
    con.close()

# Login
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("SELECT role FROM users WHERE username=? AND password=?", (u,p))
        row = cur.fetchone()
        con.close()
        if row:
            session["user"] = u
            session["role"] = row[0]
            return redirect(url_for("dashboard"))
    return render_template("login.html")

# Signup
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("INSERT INTO users(username,password,role) VALUES(?,?,?)",(u,p,'user'))
        con.commit()
        con.close()
        return redirect(url_for("login"))
    return render_template("signup.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")

# Admin dashboard
@app.route("/admin")
def admin():
    if session.get("role") != "admin":
        return redirect(url_for("dashboard"))
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("SELECT id,username,role FROM users")
    users = cur.fetchall()
    con.close()
    return render_template("admin.html", users=users)

# Delete user (admin)
@app.route("/delete/<int:id>")
def delete_user(id):
    if session.get("role") == "admin":
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("DELETE FROM users WHERE id=?", (id,))
        con.commit()
        con.close()
    return redirect(url_for("admin"))

# Convert images to PDF
@app.route("/convert", methods=["POST"])
def convert():
    images = request.files.getlist("images")
    img_list = []
    for img in images:
        path = os.path.join(UPLOAD_FOLDER, img.filename)
        img.save(path)
        img_list.append(Image.open(path).convert("RGB"))
    out = os.path.join(UPLOAD_FOLDER, "output.pdf")
    img_list[0].save(out, save_all=True, append_images=img_list[1:])
    return send_file(out, as_attachment=True)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
