import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from .main import translate_text, TTS_AVAILABLE, tts_to_file
from .languages import LANG_CODE_TO_NAME, normalize_language, get_available_language_map
from pathlib import Path
import datetime as _dt
import os


_AVAILABLE = get_available_language_map()
LANG_OPTIONS = [f"{name} ({code})" for code, name in sorted(_AVAILABLE.items(), key=lambda x: x[1])]


class TranslatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Language Translator")
        self.geometry("640x420")

        self._build_ui()

    def _build_ui(self) -> None:
        container = ttk.Frame(self, padding=12)
        container.pack(fill=tk.BOTH, expand=True)

        # Source language
        top = ttk.Frame(container)
        top.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(top, text="From (Auto-detect or choose):").pack(side=tk.LEFT)
        self.from_var = tk.StringVar(value="auto")
        self.from_combo = ttk.Combobox(top, textvariable=self.from_var, values=["auto"] + LANG_OPTIONS, width=36)
        self.from_combo.pack(side=tk.LEFT, padx=(6, 18))

        ttk.Label(top, text="To:").pack(side=tk.LEFT)
        self.to_var = tk.StringVar(value="English (en)")
        self.to_combo = ttk.Combobox(top, textvariable=self.to_var, values=LANG_OPTIONS, width=36)
        self.to_combo.pack(side=tk.LEFT, padx=(6, 0))

        # Input text
        self.input_text = tk.Text(container, height=8)
        self.input_text.pack(fill=tk.BOTH, expand=True)

        # Buttons
        btns = ttk.Frame(container)
        btns.pack(fill=tk.X, pady=8)
        self.translate_btn = ttk.Button(btns, text="Translate", command=self.on_translate)
        self.translate_btn.pack(side=tk.LEFT)

        self.tts_btn = ttk.Button(btns, text="Save Audio", command=self.on_tts, state=(tk.NORMAL if TTS_AVAILABLE else tk.DISABLED))
        self.tts_btn.pack(side=tk.LEFT, padx=8)

        # Output
        self.output_text = tk.Text(container, height=8)
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Saved audios (last 10)
        saved_frame = ttk.LabelFrame(container, text="Saved Audios (last 10)")
        saved_frame.pack(fill=tk.BOTH, expand=False, pady=(8, 0))

        list_and_btns = ttk.Frame(saved_frame)
        list_and_btns.pack(fill=tk.BOTH, expand=True)

        self.audio_list = tk.Listbox(list_and_btns, height=6)
        self.audio_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        right_btns = ttk.Frame(list_and_btns)
        right_btns.pack(side=tk.LEFT, fill=tk.Y, padx=8)

        self.play_btn = ttk.Button(right_btns, text="Play Selected", command=self.on_play_selected)
        self.play_btn.pack(fill=tk.X, pady=(0, 6))

        self.refresh_btn = ttk.Button(right_btns, text="Refresh", command=self.refresh_saved_audios)
        self.refresh_btn.pack(fill=tk.X)

        self.refresh_saved_audios()

    def on_translate(self) -> None:
        src = self.from_var.get() or "auto"
        tgt = self.to_var.get() or "English (en)"
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Empty", "Please enter text to translate.")
            return
        try:
            src_code = None if src == "auto" else normalize_language(src.split("(")[0].strip()) if "(" in src else normalize_language(src)
            tgt_code = normalize_language(tgt.split("(")[0].strip()) if "(" in tgt else normalize_language(tgt)
            translated = translate_text(text, target_lang=tgt_code, source_lang=src_code)
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert("1.0", translated)
        except Exception as exc:
            messagebox.showerror("Translation failed", str(exc))

    def on_tts(self) -> None:
        if not TTS_AVAILABLE:
            messagebox.showinfo("Unavailable", "TTS dependencies not installed.")
            return
        tgt = self.to_var.get() or "English (en)"
        text = self.output_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("No output", "Translate text first to generate speech.")
            return
        try:
            timestamp = _dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            tgt_code = normalize_language(tgt.split("(")[0].strip()) if "(" in tgt else normalize_language(tgt)
            filename = f"audio_{timestamp}_{tgt_code}.mp3"
            out_path = Path(__file__).resolve().parents[1] / "assets" / filename
            out_path.parent.mkdir(parents=True, exist_ok=True)
            tts_to_file(text, lang=tgt_code, out_path=out_path)
            self.refresh_saved_audios()
            messagebox.showinfo("Saved Audio", f"Saved audio to: {out_path}")
        except Exception as exc:
            messagebox.showerror("TTS failed", str(exc))

    def on_play_selected(self) -> None:
        selection = list(self.audio_list.curselection())
        if not selection:
            messagebox.showinfo("None selected", "Select an audio from the list.")
            return
        filename = self.audio_list.get(selection[0])
        assets_dir = Path(__file__).resolve().parents[1] / "assets"
        file_path = assets_dir / filename
        if not file_path.exists():
            messagebox.showerror("Missing file", f"File not found: {file_path}")
            return
        try:
            os.startfile(str(file_path))
        except Exception as exc:
            messagebox.showerror("Play failed", str(exc))

    def refresh_saved_audios(self) -> None:
        assets_dir = Path(__file__).resolve().parents[1] / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        files = [f for f in assets_dir.glob("*.mp3") if f.is_file()]
        files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        files = files[:10]
        self.audio_list.delete(0, tk.END)
        for f in files:
            self.audio_list.insert(tk.END, f.name)


if __name__ == "__main__":
    app = TranslatorApp()
    app.mainloop()


