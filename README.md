## 🌐 Language Translator

> A modern, multi-interface language translation tool with text-to-speech support

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

### ✨ Features

- **🌍 100+ Languages**: Support for major world languages with auto-detection
- **🎯 Multiple Interfaces**: Command-line, GUI (Tkinter), and modern web interface
- **🔊 Text-to-Speech**: Generate and play audio for translated text
- **🎨 Modern UI**: Responsive web interface with dark mode support
- **⚡ Fast Translation**: Dual-engine support (Google Translate + Deep Translator)
- **📱 Mobile Friendly**: Responsive design works on all devices

### 🚀 Quick Start

1. **Install Python 3.9+** from [python.org](https://python.org/downloads/)
2. **Clone or download** this repository
3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

### 🖥️ Usage

#### Command Line Interface

**Basic translation:**
```bash
python -m src.main -t "Hindi" "Hello, how are you?"
python -m src.main -t "French" "Good morning"
python -m src.main -t "Spanish" "How are you today?"
```

**From file or stdin:**
```bash
echo "Good morning" | python -m src.main -t "French"
cat input.txt | python -m src.main -t "German"
```

**Specify source language:**
```bash
python -m src.main -f "English" -t "German" "This is a test"
python -m src.main -f "Spanish" -t "Italian" "Hola mundo"
```

**Generate and play audio:**
```bash
python -m src.main -t "English" --tts --play "Hello world"
python -m src.main -t "Hindi" --tts --play "नमस्ते दुनिया"
```

**Save audio to file:**
```bash
python -m src.main -t "French" --tts --out "output.mp3" "Bonjour le monde"
python -m src.main -t "Japanese" --tts --out "greeting.mp3" "こんにちは"
```

#### Desktop GUI (Tkinter)

**Launch the desktop application:**
```bash
python -m src.gui
```

Features:
- Dropdown language selection with full names
- Real-time translation
- Audio generation and playback
- Recent audio history (last 10)

#### Web Interface (Modern UI)

**Start the web server:**
```bash
python -m src.web
```

**Open your browser:**
Visit `http://127.0.0.1:5000`

**Features:**
- 🎨 Modern, responsive design
- 🌙 Dark mode toggle
- 🔄 Language swap button
- 📋 Copy to clipboard
- 🔊 Instant audio playback
- 📱 Mobile-friendly interface

### 📋 Command Line Options

```bash
python -m src.main [OPTIONS] TEXT

Options:
  -t, --to TEXT           Target language (name or code) [required]
  -f, --from TEXT         Source language (name or code) [default: auto-detect]
  --tts                   Generate text-to-speech audio
  --play                  Play generated audio
  --out PATH              Output audio file path
  -h, --help              Show help message
```

### 🌍 Supported Languages

The translator supports 100+ languages including:

**Major Languages:** English, Spanish, French, German, Italian, Portuguese, Russian, Chinese (Simplified/Traditional), Japanese, Korean, Arabic, Hindi, Bengali, Turkish, Dutch, Swedish, Norwegian, Danish, Finnish, Polish, Czech, Hungarian, Romanian, Bulgarian, Croatian, Greek, Hebrew, Thai, Vietnamese, Indonesian, Malay, Filipino, Swahili, and many more.

**Language Detection:** Automatic source language detection is available for all supported languages.

### 🔧 Technical Details

- **Translation Engines:** Google Translate (primary) + Deep Translator (fallback)
- **Text-to-Speech:** Google Text-to-Speech (gTTS)
- **Audio Format:** MP3
- **Web Framework:** Flask 3.0+
- **GUI Framework:** Tkinter (built-in)
- **Dependencies:** See `requirements.txt`

### 🐛 Troubleshooting

**"Python was not found":**
- Install Python 3.9+ from [python.org](https://python.org/downloads/)
- Make sure to check "Add Python to PATH" during installation

**"No module named 'colorama'":**
- Run: `pip install -r requirements.txt`

**"Scripts is disabled on this system":**
- Run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
- Or use: `py -m src.gui` instead of activating venv

**Translation fails:**
- Check your internet connection
- Some languages may not be available in your region
- Try a different target language

**Audio playback issues:**
- Audio files are saved in `assets/` folder
- Use your system's default media player to open MP3 files

### 📁 Project Structure

```
LanguageTranslator/
├── src/
│   ├── main.py          # CLI interface
│   ├── gui.py           # Desktop GUI
│   ├── web.py           # Web server
│   ├── languages.py     # Language support
│   └── __init__.py
├── templates/
│   └── index.html       # Web UI template
├── static/
│   └── styles.css       # Web UI styles
├── assets/              # Generated audio files
├── requirements.txt     # Dependencies
└── README.md           # This file
```

### 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### 🙏 Acknowledgments

- [googletrans](https://github.com/ssut/py-googletrans) - Translation engine
- [deep-translator](https://github.com/nidhaloff/deep-translator) - Fallback translator
- [gTTS](https://github.com/pndurette/gTTS) - Text-to-speech
- [Flask](https://flask.palletsprojects.com/) - Web framework