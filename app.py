import os
from datetime import datetime
from urllib.parse import quote_plus
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

CHAT_MESSAGES = [
    {
        "name": "Nightly Bot",
        "text": "Python backend is running on Railway!",
        "time": datetime.now().strftime("%I:%M %p").lstrip("0"),
    }
]

@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "service": "nightly-backend"})

@app.route("/api/search", methods=["GET"])
def api_search():
    query = request.args.get("q", "").strip()
    engine = request.args.get("engine", "duckduckgo").lower()
    if not query:
        return jsonify({"error": "Missing query parameter 'q'."}), 400
    if query.startswith(("http://", "https://")):
        target_url = query
    elif "." in query and " " not in query:
        target_url = f"https://{query}"
    else:
        encoded = quote_plus(query)
        engines = {
            "google": f"https://www.google.com/search?q={encoded}",
            "brave": f"https://search.brave.com/search?q={encoded}",
            "duckduckgo": f"https://duckduckgo.com/?q={encoded}",
        }
        target_url = engines.get(engine, engines["duckduckgo"])
    return jsonify({"query": query, "engine": engine, "url": target_url})

@app.route("/api/chat", methods=["GET", "POST"])
def api_chat():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "Anonymous")).strip()[:24] or "Anonymous"
        text = str(data.get("text", "")).strip()[:280]
        if not text:
            return jsonify({"error": "Message text cannot be empty."}), 400
        CHAT_MESSAGES.append({
            "name": name,
            "text": text,
            "time": datetime.now().strftime("%I:%M %p").lstrip("0"),
        })
        del CHAT_MESSAGES[:-50]
    return jsonify({"messages": CHAT_MESSAGES})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
