# ⚡ BMI AI — Advanced Health Intelligence Platform

A futuristic, premium-grade BMI calculator desktop application built with Python and CustomTkinter.

---

## 🚀 Quick Start

### 1. Clone / Download the project
```
BMI_AI_APP/
├── main.py
├── requirements.txt
├── database/
├── assets/
├── gui/
│   ├── theme.py
│   ├── login.py
│   ├── dashboard.py
│   ├── calculator.py
│   ├── analytics.py
│   ├── history.py
│   ├── reports.py
│   ├── settings.py
│   └── about.py
└── utils/
    ├── bmi_logic.py
    ├── database.py
    ├── charts.py
    ├── pdf_generator.py
    └── voice_assistant.py
```

### 2. Install Python 3.10+
Download from https://python.org

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install customtkinter Pillow matplotlib reportlab pyttsx3
```

### 4. Run the app
```bash
python main.py
```

---

## 🎯 Features

| Feature | Description |
|---|---|
| 🔐 Login / Signup | Secure user accounts with password hashing |
| ⚡ BMI Calculator | kg/lbs and cm/ft toggles, activity level |
| 🤖 AI Analytics | Personalized health insights & recommendations |
| 📈 History Charts | BMI + weight trends over time |
| 📄 PDF Reports | Download professional health reports |
| 🎙️ Voice Assistant | Speak results, listen for voice commands |
| 🎨 Dark UI | Futuristic AI dashboard aesthetic |
| 🗄️ SQLite | All data stored locally, no cloud required |

---

## 🖥️ System Requirements

- Python 3.10 or higher
- Windows 10/11, macOS 12+, or Ubuntu 20.04+
- 200 MB disk space
- 512 MB RAM minimum

---

## 📦 Optional Packages

### Voice Recognition (Speech-to-text)
```bash
pip install SpeechRecognition
pip install PyAudio   # Windows: pip install pipwin && pipwin install pyaudio
```

---

## 🗂️ Data Storage

- **Database:** `BMI_AI_APP/database/users.db` (SQLite)
- **PDF Reports:** `~/BMI_AI_Reports/` (your home folder)

---

## ❓ Troubleshooting

**App won't start:**
```bash
pip install --upgrade customtkinter
```

**Charts not showing:**
```bash
pip install --upgrade matplotlib Pillow
```

**PDF generation fails:**
```bash
pip install reportlab
```

**Voice not working:**
```bash
pip install pyttsx3
# On Linux: sudo apt install espeak
```

---

## 📄 License
MIT License — Free for personal and educational use.
