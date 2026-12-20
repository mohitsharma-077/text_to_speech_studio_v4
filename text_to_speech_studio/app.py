import asyncio
import os
import time
import uuid
import edge_tts
from flask import Flask, render_template, request, send_from_directory, url_for

app = Flask(__name__)

# Configuration
AUDIO_FOLDER = os.path.join(app.root_path, "static", "audio")
MAX_TEXT_LENGTH = 2000
MAX_STORED_FILES = 6  # Keep recent files for replay/download

# Ensure the audio output directory exists
os.makedirs(AUDIO_FOLDER, exist_ok=True)

# Neural voices powered by Microsoft Edge TTS (edge-tts)
VOICE_CATALOG = {
    "en-IN": {
        "label": "Indian English",
        "flag": "IN",
        "female": "en-IN-NeerjaNeural",
        "male": "en-IN-PrabhatNeural",
    },
    "en-US": {
        "label": "American English",
        "flag": "US",
        "female": "en-US-JennyNeural",
        "male": "en-US-GuyNeural",
    },
    "en-GB": {
        "label": "British English",
        "flag": "UK",
        "female": "en-GB-SoniaNeural",
        "male": "en-GB-RyanNeural",
    },
    "en-AU": {
        "label": "Australian English",
        "flag": "AU",
        "female": "en-AU-NatashaNeural",
        "male": "en-AU-WilliamNeural",
    },
    "en-CA": {
        "label": "Canadian English",
        "flag": "CA",
        "female": "en-CA-ClaraNeural",
        "male": "en-CA-LiamNeural",
    },
    "hi-IN": {
        "label": "Hindi (हिन्दी)",
        "flag": "HI",
        "female": "hi-IN-SwaraNeural",
        "male": "hi-IN-MadhurNeural",
    },
}


def cleanup_old_audio():
    """Keep only the most recent generated MP3 files to prevent disk clutter."""
    mp3_files = []
    for filename in os.listdir(AUDIO_FOLDER):
        if filename.endswith(".mp3"):
            full_path = os.path.join(AUDIO_FOLDER, filename)
            mp3_files.append((os.path.getmtime(full_path), full_path))

    # Sort oldest first and remove excess files
    mp3_files.sort(key=lambda item: item[0])
    while len(mp3_files) >= MAX_STORED_FILES:
        _, oldest_path = mp3_files.pop(0)
        try:
            os.remove(oldest_path)
        except OSError:
            pass


async def _synthesize_async(text: str, voice: str, rate: str, pitch: str, filepath: str):
    """Run edge-tts synthesis asynchronously and save MP3 output."""
    communicator = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await communicator.save(filepath)


def generate_speech(text: str, voice: str, rate_val: int, pitch_val: int, filepath: str):
    """Format rate/pitch strings and execute async synthesis."""
    rate_str = f"{rate_val:+d}%"
    pitch_str = f"{pitch_val:+d}Hz"
    asyncio.run(_synthesize_async(text, voice, rate_str, pitch_str, filepath))


@app.route("/", methods=["GET", "POST"])
def index():
    audio_url = None
    audio_filename = None
    error = None
    entered_text = ""
    selected_accent = "en-IN"
    selected_gender = "female"
    rate_val = 0
    pitch_val = 0
    generation_time = None
    selected_voice_name = None

    if request.method == "POST":
        entered_text = request.form.get("text", "").strip()
        selected_accent = request.form.get("accent", "en-IN")
        selected_gender = request.form.get("gender", "female")

        # Validate accent and gender
        if selected_accent not in VOICE_CATALOG:
            selected_accent = "en-IN"
        if selected_gender not in ("female", "male"):
            selected_gender = "female"

        # Validate speed (-50% to +50%) and pitch (-20Hz to +20Hz)
        try:
            rate_val = max(-50, min(50, int(request.form.get("rate", 0))))
        except ValueError:
            rate_val = 0

        try:
            pitch_val = max(-20, min(20, int(request.form.get("pitch", 0))))
        except ValueError:
            pitch_val = 0

        # Handle optional .txt file upload
        uploaded_file = request.files.get("text_file")
        if uploaded_file and uploaded_file.filename:
            if not uploaded_file.filename.lower().endswith(".txt"):
                error = "Only plain text (.txt) files are supported."
            else:
                try:
                    file_content = uploaded_file.read().decode("utf-8", errors="ignore").strip()
                    if file_content:
                        entered_text = file_content
                except Exception:
                    error = "Could not read the uploaded .txt file."

        # Input validation
        if not error:
            if not entered_text:
                error = "Please enter some text or upload a .txt file before converting to speech."
            elif len(entered_text) > MAX_TEXT_LENGTH:
                error = f"Input text exceeds the maximum limit of {MAX_TEXT_LENGTH} characters."
            else:
                try:
                    cleanup_old_audio()

                    selected_voice_name = VOICE_CATALOG[selected_accent][selected_gender]
                    audio_filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"
                    filepath = os.path.join(AUDIO_FOLDER, audio_filename)

                    start_ts = time.perf_counter()
                    generate_speech(
                        text=entered_text,
                        voice=selected_voice_name,
                        rate_val=rate_val,
                        pitch_val=pitch_val,
                        filepath=filepath,
                    )
                    generation_time = round(time.perf_counter() - start_ts, 2)
                    audio_url = url_for("static", filename=f"audio/{audio_filename}")
                except Exception as exc:
                    error = (
                        "Unable to generate speech right now. "
                        "Please check your internet connection and try again."
                    )
                    app.logger.error("TTS synthesis failed: %s", exc)

    return render_template(
        "index.html",
        audio_url=audio_url,
        audio_filename=audio_filename,
        error=error,
        entered_text=entered_text,
        selected_accent=selected_accent,
        selected_accent_label=VOICE_CATALOG[selected_accent]["label"],
        selected_gender=selected_gender,
        selected_voice_name=selected_voice_name,
        rate_val=rate_val,
        pitch_val=pitch_val,
        generation_time=generation_time,
        voices=VOICE_CATALOG,
        max_length=MAX_TEXT_LENGTH,
    )


@app.route("/download/<path:filename>")
def download_audio(filename):
    """Serve the generated MP3 as a downloadable attachment."""
    safe_name = os.path.basename(filename)
    return send_from_directory(
        AUDIO_FOLDER,
        safe_name,
        as_attachment=True,
        download_name=f"tts_studio_{safe_name}",
    )


if __name__ == "__main__":
    app.run(debug=True)
