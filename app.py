
# ==========================================
# NEXVOICE AI - PROJECT 038
# PRODUCTION BACKEND API
# ==========================================

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import os

app = Flask(__name__)

# Website connection permission
CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                "https://kaman21470-jpg.github.io"
            ]
        }
    }
)

AI_NAME = "NexVoice AI"
AI_VERSION = "0.2"


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "AI": AI_NAME,
        "Version": AI_VERSION,
        "Status": "Backend Running"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "Server": "Online",
        "Status": "Healthy"
    })


@app.route("/text", methods=["POST"])
def process_text():

    data = request.get_json(silent=True) or {}
    text = data.get("text", "")

    if not isinstance(text, str) or not text.strip():
        return jsonify({
            "Status": "Error",
            "Message": "Text is required"
        }), 400

    return jsonify({
        "AI": AI_NAME,
        "Input": text,
        "Processed": True,
        "Response": "Your text was received successfully!",
        "Timestamp": datetime.now().isoformat()
    })


@app.route("/speech", methods=["POST"])
def process_speech():

    return jsonify({
        "AI": AI_NAME,
        "Module": "Speech Processing",
        "Status": "Waiting for real audio engine",
        "Message": "Speech endpoint is working"
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
  
