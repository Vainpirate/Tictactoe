from flask import Flask, render_template, request, redirect, session
from game import TicTacToe
from ai import best_move
import sqlite3

ADMIN_USERNAME = "Vainpirate"
ADMIN_PASSWORD = "didanyonewon"

app = Flask(__name__)
import os
app.secret_key = os.environ.get("SECRET_KEY", "fallbacksecret")

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect("players.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS players (
            name TEXT PRIMARY KEY,
            win INTEGER DEFAULT 0,
            lose INTEGER DEFAULT 0,
            draw INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

init_db()


def update_score(name, result):
    conn = sqlite3.connect("players.db")
    c = conn.cursor()

    c.execute("SELECT * FROM players WHERE name=?", (name,))
    if not c.fetchone():
        c.execute("INSERT INTO players (name) VALUES (?)", (name,))

    if result == "win":
        c.execute("UPDATE players SET win = win + 1 WHERE name=?", (name,))
    elif result == "lose":
        c.execute("UPDATE players SET lose = lose + 1 WHERE name=?", (name,))
    elif result == "draw":
        c.execute("UPDATE players SET draw = draw + 1 WHERE name=?", (name,))

    conn.commit()
    conn.close()


def get_score(name):
    conn = sqlite3.connect("players.db")
    c = conn.cursor()
    c.execute("SELECT win, lose, draw FROM players WHERE name=?", (name,))
    result = c.fetchone()
    conn.close()
    return result if result else (0, 0, 0)


# =========================
#        ROUTES
# =========================

@app.route("/", methods=["GET", "POST"])
def home():

    # Player enters name
    if request.method == "POST":
        session["name"] = request.form.get("name")
        session["board"] = [" "] * 9   # New board per user
        return redirect("/")

    name = session.get("name")

    if not name:
        return render_template("index.html", name=None)

    # Create game from session board
    if "board" not in session:
        session["board"] = [" "] * 9

    game = TicTacToe()
    game.board = session["board"]

    winner = game.check_winner()

    if winner:
        if winner == "O":
            update_score(name, "win")
        elif winner == "X":
            update_score(name, "lose")
        elif winner == "Draw":
            update_score(name, "draw")

        session.pop("board")  # Reset board after result

    score = get_score(name)

    return render_template("index.html",
                           board=game.board,
                           winner=winner,
                           name=name,
                           score=score)


@app.route("/move/<int:position>")
def move(position):

    if "board" not in session:
        return redirect("/")

    game = TicTacToe()
    game.board = session["board"]

    if game.check_winner() is None:
        if game.make_move(position, "O"):
            if game.check_winner() is None:
                ai_move = best_move(game)
                game.make_move(ai_move, "X")

    session["board"] = game.board

    return redirect("/")


@app.route("/reset")
def reset():
    session["board"] = [" "] * 9
    return redirect("/")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =========================
#        ADMIN
# =========================

@app.route("/developer")
def developer():
    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect("players.db")
    c = conn.cursor()

    c.execute("""
        SELECT name, win, lose, draw,
        (CASE 
            WHEN (win + lose + draw) > 0 
            THEN ROUND((win * 100.0) / (win + lose + draw), 2)
            ELSE 0 
        END) as win_rate
        FROM players
        ORDER BY win DESC
    """)

    players = c.fetchall()
    conn.close()

    return render_template("developer.html", players=players)


@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/developer")

    return render_template("admin_login.html")


@app.route("/stats")
def stats():
    if not session.get("admin"):
        return {"error": "Unauthorized"}, 403

    conn = sqlite3.connect("players.db")
    c = conn.cursor()
    c.execute("SELECT name, win, lose, draw FROM players")
    rows = c.fetchall()
    conn.close()

    data = {}
    for r in rows:
        data[r[0]] = {
            "wins": r[1],
            "loss": r[2],
            "draw": r[3]
        }

    return data


if __name__ == "__main__":
    app.run()