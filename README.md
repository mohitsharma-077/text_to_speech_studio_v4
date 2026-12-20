# Text-to-Speech Studio (Neural TTS System)

A modern web-based Text-to-Speech Conversion System built with HTML5, CSS3, JavaScript, Python (Flask), and Microsoft Neural Voices (`edge-tts`).

## Features
- 6 Accents & Languages: Indian English, American English, British English, Australian English, Canadian English, and Hindi (हिन्दी)
- Female & Male neural voice selection for every accent
- Speech Speed slider (-50% to +50%) and Voice Pitch slider (-20Hz to +20Hz)
- Interactive mouse-tracked spotlight glow, card hover illumination, and magnetic shimmer button
- Instant in-browser audio playback with animated equalizer bars and one-click MP3 download
- `.txt` file upload, live word/character counter, estimated duration, and 1-click sample presets

## Setup & Run (Windows)
1. Open Command Prompt inside the `text_to_speech_studio` folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.
