import argparse
import sys
from pathlib import Path
from typing import Optional

from colorama import Fore, Style, init as colorama_init
from .languages import normalize_language

TTS_AVAILABLE = True
try:
    from gtts import gTTS
    try:
        from playsound import playsound  # type: ignore
    except Exception:
        playsound = None  # type: ignore
except Exception:
    TTS_AVAILABLE = False

GT_AVAILABLE = True
try:
    from googletrans import Translator as GoogleTranslator
except Exception:
    GT_AVAILABLE = False

DT_AVAILABLE = True
try:
    from deep_translator import GoogleTranslator as DeepTranslator
except Exception:
    DT_AVAILABLE = False


def translate_text(text: str, target_lang: str, source_lang: Optional[str] = None) -> str:
    last_error: Optional[Exception] = None

    if GT_AVAILABLE:
        try:
            gt = GoogleTranslator()
            result = gt.translate(text, dest=target_lang, src=source_lang or 'auto')
            return result.text
        except Exception as exc:  # Fallback to deep-translator
            last_error = exc

    if DT_AVAILABLE:
        try:
            # deep-translator expects language names or codes; auto is handled by specifying source='auto'
            result = DeepTranslator(source=source_lang or 'auto', target=target_lang).translate(text)
            return result
        except Exception as exc:
            last_error = exc

    raise RuntimeError(f"No translator available or all translators failed: {last_error}")


def tts_to_file(text: str, lang: str, out_path: Path) -> Path:
    if not TTS_AVAILABLE:
        raise RuntimeError("gTTS/playsound not available. Install dependencies first.")
    tts = gTTS(text=text, lang=lang)
    tts.save(str(out_path))
    return out_path


def main(argv: Optional[list[str]] = None) -> int:
    colorama_init()
    parser = argparse.ArgumentParser(description="Simple Language Translator (CLI)")
    parser.add_argument("text", nargs='*', help="Text to translate. If omitted, reads from stdin.")
    parser.add_argument("-t", "--to", dest="to_lang", required=True, help="Target language code or name, e.g. 'en' or 'Hindi'.")
    parser.add_argument("-f", "--from", dest="from_lang", default=None, help="Source language code or name. Defaults to auto-detect.")
    parser.add_argument("--tts", action="store_true", help="Generate speech for the translated text.")
    parser.add_argument("--play", action="store_true", help="Play the generated speech audio.")
    parser.add_argument("--out", dest="out", default=None, help="Output audio filepath when using --tts. Defaults to assets/tts.mp3")

    args = parser.parse_args(argv)

    input_text = " ".join(args.text).strip()
    if not input_text:
        input_text = sys.stdin.read().strip()
    if not input_text:
        print(Fore.RED + "No input text provided." + Style.RESET_ALL)
        return 2

    try:
        to_code = normalize_language(args.to_lang)
        from_code = normalize_language(args.from_lang) if args.from_lang else None
        translated = translate_text(input_text, target_lang=to_code, source_lang=from_code)
        print(Fore.GREEN + translated + Style.RESET_ALL)
    except Exception as exc:
        print(Fore.RED + f"Translation failed: {exc}" + Style.RESET_ALL)
        return 1

    if args.tts:
        try:
            out_path = Path(args.out) if args.out else Path(__file__).resolve().parents[1] / "assets" / "tts.mp3"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            tts_to_file(translated, lang=to_code, out_path=out_path)
            print(Fore.CYAN + f"Saved TTS audio to {out_path}" + Style.RESET_ALL)
            if args.play:
                if 'playsound' in globals() and playsound:
                    playsound(str(out_path))
                else:
                    # Fallback: open with default system player
                    import os
                    os.startfile(str(out_path))
        except Exception as exc:
            print(Fore.YELLOW + f"TTS failed: {exc}" + Style.RESET_ALL)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())


