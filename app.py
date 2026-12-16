
from flask import Flask, render_template, request, jsonify, session
import sqlite3
import uuid
from chatbot import get_bot_response

app = Flask(__name__)
app.secret_key = "change_this_to_a_private_secret_key"

DATABASE = "database.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Support an older messages table without chat_id
    columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(messages)"
        ).fetchall()
    ]

    if "chat_id" not in columns:
        conn.execute(
            "ALTER TABLE messages ADD COLUMN chat_id TEXT"
        )

    # Move old messages into a previous conversation
    old_messages = conn.execute("""
        SELECT COUNT(*) AS total
        FROM messages
        WHERE chat_id IS NULL
    """).fetchone()["total"]

    if old_messages:
        old_chat_id = str(uuid.uuid4())

        conn.execute(
            "INSERT INTO chats (id, title) VALUES (?, ?)",
            (old_chat_id, "Previous Chat")
        )

        conn.execute(
            "UPDATE messages SET chat_id = ? WHERE chat_id IS NULL",
            (old_chat_id,)
        )

    conn.commit()
    conn.close()


# ---------------- CHAT HELPERS ----------------

def create_new_chat():
    chat_id = str(uuid.uuid4())

    conn = get_db()
    conn.execute(
        "INSERT INTO chats (id, title) VALUES (?, ?)",
        (chat_id, "New Chat")
    )
    conn.commit()
    conn.close()

    session["chat_id"] = chat_id
    return chat_id


def get_current_chat():
    chat_id = session.get("chat_id")

    if chat_id:
        conn = get_db()
        chat = conn.execute(
            "SELECT id FROM chats WHERE id = ?",
            (chat_id,)
        ).fetchone()
        conn.close()

        if chat:
            return chat_id

    return create_new_chat()


# ---------------- HOME ----------------

@app.route("/")
def home():
    get_current_chat()
    return render_template("index.html")


# ---------------- CREATE NEW CHAT ----------------

@app.route("/new_chat", methods=["POST"])
def new_chat():
    chat_id = create_new_chat()

    return jsonify({
        "success": True,
        "chat_id": chat_id
    })


# ---------------- GET ALL CHATS ----------------

@app.route("/chats")
def get_chats():
    conn = get_db()

    chats = conn.execute("""
        SELECT id, title, created_at
        FROM chats
        ORDER BY created_at DESC, rowid DESC
    """).fetchall()

    conn.close()

    return jsonify([dict(chat) for chat in chats])


# ---------------- SELECT OLD CHAT ----------------

@app.route("/select_chat/<chat_id>", methods=["POST"])
def select_chat(chat_id):
    conn = get_db()

    chat = conn.execute(
        "SELECT id FROM chats WHERE id = ?",
        (chat_id,)
    ).fetchone()

    conn.close()

    if not chat:
        return jsonify({"error": "Chat not found"}), 404

    session["chat_id"] = chat_id

    return jsonify({"success": True})


# ---------------- SEND MESSAGE ----------------

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()
    chat_id = data.get("chat_id") or get_current_chat()

    if not user_message:
        return jsonify({
            "error": "Message cannot be empty"
        }), 400

    conn = get_db()

    chat_exists = conn.execute(
        "SELECT id FROM chats WHERE id = ?",
        (chat_id,)
    ).fetchone()

    if not chat_exists:
        conn.close()
        return jsonify({"error": "Chat not found"}), 404

    bot_reply = get_bot_response(user_message)

    conn.execute("""
        INSERT INTO messages (chat_id, sender, message)
        VALUES (?, ?, ?)
    """, (chat_id, "user", user_message))

    conn.execute("""
        INSERT INTO messages (chat_id, sender, message)
        VALUES (?, ?, ?)
    """, (chat_id, "bot", bot_reply))

    # Set title using the first user message
    conn.execute("""
        UPDATE chats
        SET title = ?
        WHERE id = ? AND title = 'New Chat'
    """, (user_message[:35], chat_id))

    conn.commit()
    conn.close()

    session["chat_id"] = chat_id

    return jsonify({
        "success": True,
        "reply": bot_reply
    })


# ---------------- CURRENT CHAT HISTORY ----------------

@app.route("/history")
def history():
    chat_id = get_current_chat()

    conn = get_db()

    messages = conn.execute("""
        SELECT sender, message, created_at
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,)).fetchall()

    conn.close()

    return jsonify({
        "chat_id": chat_id,
        "messages": [dict(row) for row in messages]
    })


# ---------------- INDIVIDUAL CHAT HISTORY ----------------

@app.route("/history/<chat_id>")
def individual_history(chat_id):
    conn = get_db()

    chat = conn.execute(
        "SELECT id FROM chats WHERE id = ?",
        (chat_id,)
    ).fetchone()

    if not chat:
        conn.close()
        return jsonify({"error": "Chat not found"}), 404

    messages = conn.execute("""
        SELECT sender, message, created_at
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,)).fetchall()

    conn.close()

    return jsonify([dict(row) for row in messages])


# ---------------- DELETE ONE CHAT ----------------

@app.route("/delete_chat/<chat_id>", methods=["DELETE"])
def delete_chat(chat_id):
    conn = get_db()

    chat = conn.execute(
        "SELECT id FROM chats WHERE id = ?",
        (chat_id,)
    ).fetchone()

    if not chat:
        conn.close()
        return jsonify({"error": "Chat not found"}), 404

    conn.execute(
        "DELETE FROM messages WHERE chat_id = ?",
        (chat_id,)
    )

    conn.execute(
        "DELETE FROM chats WHERE id = ?",
        (chat_id,)
    )

    conn.commit()
    conn.close()

    new_chat_id = None

    if session.get("chat_id") == chat_id:
        new_chat_id = create_new_chat()

    return jsonify({
        "success": True,
        "new_chat_id": new_chat_id
    })


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
