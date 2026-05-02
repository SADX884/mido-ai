import os
import uuid
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise Exception("❌ حط API_KEY في .env")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# 👤 users (تجريبي)
users = {
    "mido": "123456"
}

logged_sessions = {}
chat_sessions = {}

SYSTEM = {
    "role": "system",
    "content": "أنت Mido GPT 🔥 رد بالعربي بشكل مختصر واحترافي."
}

@app.route("/")
def home():
    return send_from_directory(app.static_folder, "index.html")

# 🔐 Login
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    u = data.get("username")
    p = data.get("password")

    if u in users and users[u] == p:
        sid = str(uuid.uuid4())
        logged_sessions[sid] = u
        return jsonify({"success": True, "session_id": sid})

    return jsonify({"success": False}), 401

# 💬 Chat
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    msg = data.get("message")
    sid = data.get("session_id")

    if sid not in logged_sessions:
        return jsonify({"error": "❌ لازم تعمل Login"}), 403

    if sid not in chat_sessions:
        chat_sessions[sid] = [SYSTEM]

    chat_sessions[sid].append({"role": "user", "content": msg})

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": chat_sessions[sid],
        "temperature": 0.7
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        res = requests.post(GROQ_URL, json=payload, headers=headers, timeout=30)
        result = res.json()

        reply = result["choices"][0]["message"]["content"]

        chat_sessions[sid].append({"role": "assistant", "content": reply})

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"error": str(e)})
        

if __name__ == "__main__":
    print("🚀 http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)