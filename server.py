from flask import Flask, render_template, request, redirect, session
import subprocess

app = Flask(__name__)
app.secret_key = "secret123"

process = None
PASSWORD = "1234"

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == PASSWORD:
            session["logged_in"] = True
            return redirect("/panel")
    return render_template("login.html")

@app.route("/panel")
def panel():
    if not session.get("logged_in"):
        return redirect("/")
    return render_template("index.html")

@app.route("/start")
def start():
    global process
    if not session.get("logged_in"):
        return redirect("/")

    if process is None:
        process = subprocess.Popen(["python", "bot.py"])
        return "✅ Bot Started"
    return "⚠️ Already Running"

@app.route("/stop")
def stop():
    global process
    if not session.get("logged_in"):
        return redirect("/")

    if process:
        process.terminate()
        process = None
        return "🛑 Bot Stopped"
    return "⚠️ Not Running"

app.run(host="0.0.0.0", port=3000)