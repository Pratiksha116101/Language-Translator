from typing import Dict, Set
from functools import lru_cache

# Popular/world languages list with ISO 639-1 codes
# Note: gTTS and translators expect these codes. Some languages may have region variants (e.g., zh-CN, zh-TW)

LANG_CODE_TO_NAME: Dict[str, str] = {
    "af": "Afrikaans",
    "am": "Amharic",
    "ar": "Arabic",
    "az": "Azerbaijani",
    "be": "Belarusian",
    "bg": "Bulgarian",
    "bn": "Bengali",
    "bs": "Bosnian",
    "ca": "Catalan",
    "ceb": "Cebuano",
    "co": "Corsican",
    "cs": "Czech",
    "cy": "Welsh",
    "da": "Danish",
    "de": "German",
    "el": "Greek",
    "en": "English",
    "eo": "Esperanto",
    "es": "Spanish",
    "et": "Estonian",
    "eu": "Basque",
    "fa": "Persian",
    "fi": "Finnish",
    "fil": "Filipino",
    "fr": "French",
    "fy": "Frisian",
    "ga": "Irish",
    "gd": "Scots Gaelic",
    "gl": "Galician",
    "gu": "Gujarati",
    "ha": "Hausa",
    "haw": "Hawaiian",
    "he": "Hebrew",
    "hi": "Hindi",
    "hmn": "Hmong",
    "hr": "Croatian",
    "ht": "Haitian Creole",
    "hu": "Hungarian",
    "hy": "Armenian",
    "id": "Indonesian",
    "ig": "Igbo",
    "is": "Icelandic",
    "it": "Italian",
    "ja": "Japanese",
    "jv": "Javanese",
    "ka": "Georgian",
    "kk": "Kazakh",
    "km": "Khmer",
    "kn": "Kannada",
    "ko": "Korean",
    "ku": "Kurdish",
    "ky": "Kyrgyz",
    "la": "Latin",
    "lb": "Luxembourgish",
    "lo": "Lao",
    "lt": "Lithuanian",
    "lv": "Latvian",
    "mk": "Macedonian",
    "mg": "Malagasy",
    "mi": "Maori",
    "mn": "Mongolian",
    "mr": "Marathi",
    "ms": "Malay",
    "mt": "Maltese",
    "my": "Myanmar (Burmese)",
    "ne": "Nepali",
    "nl": "Dutch",
    "no": "Norwegian",
    "ny": "Chichewa",
    "or": "Odia",
    "pa": "Punjabi",
    "pl": "Polish",
    "ps": "Pashto",
    "pt": "Portuguese",
    "ro": "Romanian",
    "ru": "Russian",
    "sd": "Sindhi",
    "si": "Sinhala",
    "sk": "Slovak",
    "sl": "Slovenian",
    "sm": "Samoan",
    "sn": "Shona",
    "so": "Somali",
    "sq": "Albanian",
    "sr": "Serbian",
    "st": "Sesotho",
    "su": "Sundanese",
    "sv": "Swedish",
    "sw": "Swahili",
    "ta": "Tamil",
    "te": "Telugu",
    "tg": "Tajik",
    "th": "Thai",
    "tr": "Turkish",
    "uk": "Ukrainian",
    "ur": "Urdu",
    "uz": "Uzbek",
    "vi": "Vietnamese",
    "xh": "Xhosa",
    "yi": "Yiddish",
    "yo": "Yoruba",
    "zh-cn": "Chinese (Simplified)",
    "zh-tw": "Chinese (Traditional)",
    "zu": "Zulu",
}

# Build reverse map (case-insensitive names)
LANG_NAME_TO_CODE: Dict[str, str] = {name.lower(): code for code, name in LANG_CODE_TO_NAME.items()}

# Common aliases normalization
ALIASES: Dict[str, str] = {
    "zh": "zh-cn",
    "zh_cn": "zh-cn",
    "zh_tw": "zh-tw",
    "he": "iw",  # googletrans legacy code
    "jw": "jv",
    "fil": "tl",
}

def normalize_language(value: str) -> str:
    """Accept language code or name (case-insensitive), return ISO code used by translators.
    Raises ValueError if unknown.
    """
    v = value.strip().lower()
    if v == "auto":
        return "auto"
    if v in ALIASES:
        return ALIASES[v]
    if v in LANG_CODE_TO_NAME:
        return v
    if v in LANG_NAME_TO_CODE:
        return LANG_NAME_TO_CODE[v]
    raise ValueError(f"Unknown language: {value}")


def _googletrans_supported_codes() -> Set[str]:
    try:
        from googletrans import LANGUAGES as GT_LANGUAGES  # type: ignore
        return set(GT_LANGUAGES.keys())
    except Exception:
        return set()


def _deep_translator_supported_codes() -> Set[str]:
    try:
        from deep_translator import GoogleTranslator as DT
        # deep-translator may return dict name->code or code->name depending on version
        lang_dict = DT.get_supported_languages(as_dict=True)  # type: ignore
        codes: Set[str] = set()
        if isinstance(lang_dict, dict):
            for k, v in lang_dict.items():
                # Collect values that look like codes
                if isinstance(v, str) and len(v) <= 7:
                    codes.add(v.lower())
                # Also collect keys if they look like codes
                if isinstance(k, str) and len(k) <= 7 and ("-" in k or k.isalpha()):
                    codes.add(k.lower())
        return codes
    except Exception:
        return set()


def _is_googletrans_operational() -> bool:
    try:
        from googletrans import Translator as GT  # type: ignore
        t = GT()
        # quick health-check translation
        res = t.translate("ok", dest="en", src="auto")
        return bool(getattr(res, "text", ""))
    except Exception:
        return False


def _is_deep_translator_operational() -> bool:
    try:
        from deep_translator import GoogleTranslator as DT  # type: ignore
        res = DT(source="auto", target="en").translate("ok")
        return isinstance(res, str) and len(res) > 0
    except Exception:
        return False


def get_available_language_map() -> Dict[str, str]:
    """Return code->name filtered to languages supported by at least one translator.
    Falls back to the static map if detection fails.
    """
    runtime = _get_runtime_supported_map()
    if runtime:
        return runtime
    # fallback to static detection if runtime probing failed
    gt_ok = _is_googletrans_operational()
    dt_ok = _is_deep_translator_operational()
    gt_codes = _googletrans_supported_codes() if gt_ok else set()
    dt_codes = _deep_translator_supported_codes() if dt_ok else set()
    supported = (gt_codes | dt_codes)
    if not supported:
        return LANG_CODE_TO_NAME
    filtered: Dict[str, str] = {}
    for code, name in LANG_CODE_TO_NAME.items():
        code_l = code.lower()
        if code_l in supported or code.upper() in supported:
            filtered[code] = name
    return filtered


@lru_cache(maxsize=1)
def _get_runtime_supported_map() -> Dict[str, str]:
    """Fast detection without live network translation.
    Combines the language code listings from available libraries.
    """
    gt_codes = _googletrans_supported_codes()
    dt_codes = _deep_translator_supported_codes()
    supported_codes = (gt_codes | dt_codes)
    if not supported_codes:
        return LANG_CODE_TO_NAME
    result: Dict[str, str] = {}
    for code, name in LANG_CODE_TO_NAME.items():
        if code.lower() in supported_codes or code.upper() in supported_codes:
            result[code] = name
    return result


