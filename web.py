from __future__ import annotations

from flask import Flask, render_template, request, jsonify, send_from_directory
from pathlib import Path
import datetime as _dt
from .main import translate_text, TTS_AVAILABLE, tts_to_file
from .languages import LANG_CODE_TO_NAME, normalize_language, get_available_language_map


BASE_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / "assets"

app = Flask(__name__, static_folder=str(BASE_DIR / "static"), template_folder=str(BASE_DIR / "templates"))


@app.get("/")
def index():
    available = get_available_language_map()
    lang_options = sorted([(code, name) for code, name in available.items()], key=lambda x: x[1])
    return render_template("index.html", lang_options=lang_options, tts_available=TTS_AVAILABLE)


@app.post("/api/translate")
def api_translate():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    to_lang = data.get("to")
    from_lang = data.get("from")
    if not text or not to_lang:
        return jsonify({"error": "text and to are required"}), 400
    try:
        to_code = normalize_language(to_lang)
        from_code = normalize_language(from_lang) if from_lang else None
        translated = translate_text(text, target_lang=to_code, source_lang=from_code)
        return jsonify({"translated": translated, "to": to_code, "from": from_code or "auto"})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/api/save-audio")
def api_save_audio():
    if not TTS_AVAILABLE:
        return jsonify({"error": "TTS not available on server"}), 400
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    lang = data.get("lang")
    if not text or not lang:
        return jsonify({"error": "text and lang are required"}), 400
    try:
        lang_code = normalize_language(lang)
        timestamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"audio_{timestamp}_{lang_code}.mp3"
        ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = ASSETS_DIR / filename
        tts_to_file(text, lang=lang_code, out_path=out_path)
        return jsonify({"saved": filename})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.get("/api/audios")
def api_audios():
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    files = [f for f in ASSETS_DIR.glob("*.mp3") if f.is_file()]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    files = files[:10]
    return jsonify({"audios": [f.name for f in files]})


@app.get("/audios/<path:filename>")
def get_audio(filename: str):
    return send_from_directory(str(ASSETS_DIR), filename, as_attachment=False, mimetype="audio/mpeg")


def run():
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    run()


