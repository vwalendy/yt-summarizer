# yt-summarizer

A small personal Python project that takes a YouTube link, fetches the video transcript, and produces a summary:

- using OpenAI's API **if an API key with available quota is configured**, or  
- falling back to a **local lightweight summarizer** that requires no external API.

---

## ✨ Features

- Input: a **YouTube video URL**
- Automatic retrieval of **subtitles** (FR or EN) using `yt-dlp`
- Displays a **preview** of the transcription
- Generates a **summary**:
  - via the OpenAI API (model `gpt-4.1-mini`) when available  
  - OR via a **local fallback summarizer** (no internet or credits required)

---

## 🧱 Requirements

- Python 3.10+
- `pip`
- Internet connection (for YouTube subtitle retrieval)
- (Optional) An OpenAI API key **with billing enabled** to use the real AI summarizer

> ⚠️ Note: A ChatGPT Plus subscription **does not** give API credits.  
> To use OpenAI inside this script, you must have actual API billing/credits.

---

## 🚀 Installation

Clone the repository and enter the project folder:

```bash
cd yt-summarizer
Create and activate a virtual environment:

bash
Copier le code
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
Install dependencies:

bash
Copier le code
pip install yt-dlp requests openai
🔑 (Optional) OpenAI API Configuration
If you want to enable the real AI summarization, set your API key:

bash
Copier le code
export OPENAI_API_KEY="YOUR_API_KEY_HERE"   # macOS / Linux
# setx OPENAI_API_KEY "YOUR_API_KEY_HERE"   # Windows (restart terminal)
Make sure your OpenAI account has available credits — otherwise you'll get an
insufficient_quota error.

If no key is set (or no credits remain), the program automatically falls back to the offline summarizer.

▶️ Usage
Run the script:

bash
Copier le code
python main.py
It will:

Ask for a YouTube link.

Download the video subtitles (if available).

Show a preview of the transcript.

Attempt to summarize using OpenAI:

If successful → displays AI-generated summary

If it fails (no quota, no API key, etc.) → displays a local simplified summary

🧠 Local Fallback Summarizer
If OpenAI is unavailable, the script:

splits the transcript into sentences,

takes the first few sentences (configurable),

returns a simple text summary marked with:

text
Copier le code
(Summary generated without external AI)
This keeps the project fully usable without paying anything.

🔮 Possible Future Improvements
Bullet-point structured summaries

"Short / Medium / Detailed" summary modes

Choose summary language (FR or EN)

Web UI (Flask / FastAPI) or simple desktop GUI

Support for YouTube playlists

Smarter local summarizer (keyword scoring, TF-IDF, etc.)

📂 Project Structure
arduino
Copier le code
yt-summarizer/
├── .venv/          # virtual environment (usually ignored in git)
├── main.py         # main script
└── README.md       # this file
