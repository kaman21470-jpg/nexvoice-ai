
# ==========================================
# NEXVOICE AI - PROJECT 039
# REAL AUDIO PROCESSING ENGINE
# ==========================================

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import os
import io
import wave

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
AI_VERSION = "0.3"

MAX_AUDIO_SIZE = 10 * 1024 * 1024
MAX_DURATION = 30


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "AI": AI_NAME,
        "Version": AI_VERSION,
        "Status": "Backend Running",
        "Project": "039"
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

    if "audio" not in request.files:
        return jsonify({
            "Status": "Error",
            "Message": "Please upload a WAV audio file"
        }), 400

    audio_file = request.files["audio"]

    if not audio_file.filename:
        return jsonify({
            "Status": "Error",
            "Message": "No audio file selected"
        }), 400

    if not audio_file.filename.lower().endswith(".wav"):
        return jsonify({
            "Status": "Error",
            "Message": "Only WAV files are supported"
        }), 400

    audio_data = audio_file.read(MAX_AUDIO_SIZE + 1)

    if not audio_data:
        return jsonify({
            "Status": "Error",
            "Message": "Audio file is empty"
        }), 400

    if len(audio_data) > MAX_AUDIO_SIZE:
        return jsonify({
            "Status": "Error",
            "Message": "Audio file exceeds 10 MB limit"
        }), 413

    try:
        with wave.open(io.BytesIO(audio_data), "rb") as audio:

            channels = audio.getnchannels()
            sample_width = audio.getsampwidth()
            sample_rate = audio.getframerate()
            frames = audio.getnframes()

            duration = frames / sample_rate

            if channels not in (1, 2):
                raise ValueError("Only mono or stereo audio is supported")

            if sample_rate < 8000 or sample_rate > 48000:
                raise ValueError("Unsupported sample rate")

            if duration <= 0 or duration > MAX_DURATION:
                raise ValueError("Audio duration must be between 0 and 30 seconds")

            if sample_width not in (1, 2, 3, 4):
                raise ValueError("Unsupported audio sample width")

        return jsonify({
            "AI": AI_NAME,
            "Project": "039",
            "Module": "Real Audio Processing",
            "Status": "Audio Processed Successfully",
            "Filename": audio_file.filename,
            "File Size": len(audio_data),
            "Format": "WAV",
            "Sample Rate": sample_rate,
            "Duration": round(duration, 3),
            "Channels": channels,
            "Audio Frames": frames,
            "Sample Width": sample_width,
            "Processed": True,
            "Speech Recognition": "Not Integrated Yet",
            "Timestamp": datetime.now().isoformat()
        })

    except (wave.Error, EOFError, ValueError, ZeroDivisionError):
        return jsonify({
            "AI": AI_NAME,
            "Status": "Error",
            "Message": "Invalid or unsupported WAV audio file"
        }), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
    
