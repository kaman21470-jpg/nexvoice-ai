
# ==================================================
# NEXVOICE AI - PROJECT 041
# REAL AI TEXT TO SPEECH BACKEND
# ==================================================

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
from piper_tts import PiperVoice

import os
import io
import gc
import wave
import threading
import urllib.request

app = Flask(__name__)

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
AI_VERSION = "0.4"

MAX_AUDIO_SIZE = 10 * 1024 * 1024
MAX_DURATION = 30
MAX_TEXT_LENGTH = 500

MODEL_DIR = "/tmp/nexvoice_models"
os.makedirs(MODEL_DIR, exist_ok=True)

VOICES = {
    "hi": {
        "name": "Hindi Pratham",
        "model": "hi_IN-pratham-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/pratham/medium/hi_IN-pratham-medium"
    },
    "en": {
        "name": "English John",
        "model": "en_US-john-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/john/medium/en_US-john-medium"
    }
}

voice_lock = threading.RLock()
loaded_voice = None
loaded_model = None


def download_model(language):

    info = VOICES[language]
    model_name = info["model"]

    model_path = os.path.join(
        MODEL_DIR,
        model_name + ".onnx"
    )

    config_path = model_path + ".json"

    files = [
        (info["url"] + ".onnx", model_path),
        (info["url"] + ".onnx.json", config_path)
    ]

    for url, path in files:

        if os.path.exists(path) and os.path.getsize(path) > 100:
            continue

        temporary = path + ".part"

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "NexVoice-AI"}
            )

            with urllib.request.urlopen(
                req,
                timeout=180
            ) as response:

                with open(temporary, "wb") as output:

                    while True:
                        chunk = response.read(1024 * 1024)

                        if not chunk:
                            break

                        output.write(chunk)

            os.replace(temporary, path)

        finally:

            if os.path.exists(temporary):
                os.remove(temporary)

    return model_path


def load_voice(language):

    global loaded_voice, loaded_model

    model_name = VOICES[language]["model"]

    if loaded_model == model_name and loaded_voice is not None:
        return loaded_voice

    loaded_voice = None
    loaded_model = None

    gc.collect()

    model_path = download_model(language)

    loaded_voice = PiperVoice.load(model_path)
    loaded_model = model_name

    return loaded_voice


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "AI": AI_NAME,
        "Version": AI_VERSION,
        "Status": "Backend Running",
        "Project": "041"
    })


@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "Server": "Online",
        "Status": "Healthy",
        "Timestamp": datetime.now().isoformat()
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


@app.route("/generate", methods=["POST"])
def generate_audio():

    data = request.get_json(silent=True) or {}

    text = data.get("text", "")
    language = data.get("language", "en")

    if not isinstance(text, str) or not text.strip():

        return jsonify({
            "Status": "Error",
            "Message": "Text is required"
        }), 400

    if len(text) > MAX_TEXT_LENGTH:

        return jsonify({
            "Status": "Error",
            "Message": "Maximum 500 characters allowed"
        }), 400

    if language not in VOICES:

        return jsonify({
            "Status": "Error",
            "Message": "Choose Hindi (hi) or English (en)"
        }), 400

    try:

        with voice_lock:

            voice = load_voice(language)

            audio_buffer = io.BytesIO()

            with wave.open(audio_buffer, "wb") as wav_file:

                voice.synthesize_wav(
                    text.strip(),
                    wav_file
                )

            audio_buffer.seek(0)

        return send_file(
            audio_buffer,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="nexvoice_" + language + ".wav"
        )

    except Exception as error:

        app.logger.exception("AI Voice Generation Error")

        return jsonify({
            "AI": AI_NAME,
            "Status": "Error",
            "Message": "AI Voice Generation Failed",
            "Detail": str(error)[:250]
        }), 500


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

            if sample_rate <= 0:
                raise ValueError("Invalid sample rate")

            duration = frames / sample_rate

            if channels not in (1, 2):
                raise ValueError("Unsupported channels")

            if sample_rate < 8000 or sample_rate > 48000:
                raise ValueError("Unsupported sample rate")

            if duration <= 0 or duration > MAX_DURATION:
                raise ValueError("Unsupported duration")

            if sample_width not in (1, 2, 3, 4):
                raise ValueError("Unsupported sample width")

        return jsonify({
            "AI": AI_NAME,
            "Project": "039",
            "Module": "Audio Processing",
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

    app.run(
        host="0.0.0.0",
        port=port
    )
    
