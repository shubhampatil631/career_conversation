 ** `README.md`**
# Career Conversation API 🎯

This project is a backend service that simulates an **AI Interview Agent**.  
It allows candidates to upload resumes (PDF/DOCX), automatically extracts details, generates technical interview questions, evaluates answers, and produces a summary with scores.

---

## 🚀 Features
- Resume parsing:
  - Extracts **name, email, phone, education, experience, projects**
  - Supports **PDF** and **DOCX**
- Interview flow:
  - Generates questions of increasing difficulty (easy → hard)
  - Evaluates answers automatically using a language model
  - Tracks scores per candidate
  - Generates summary at the end
- REST API powered by **FastAPI**
- Candidate data is persisted in `src/data/candidates.json`

---

## 📂 Project Structure

```

career_conversation/
│── src/
│   ├── chat_agent.py      # InterviewAgent: Q generation, scoring, summary
│   ├── tools.py           # Resume parsing, file storage, OpenAI client
│   ├── utils.py           # Env loader
│   └── data/
│       └── candidates.json # Candidate store (auto-created)
│
│── server.py              # FastAPI app (main entrypoint)
│── main.py                # Optional entry script
│── requirements.txt       # Dependencies
│── pyproject.toml         # Optional for Poetry/PDM
│── .env                   # Environment variables
│── readme.md              # Documentation

````

---

## ⚙️ Installation

1. Clone the repo:

```bash
git clone https://github.com/yourusername/career_conversation.git
cd career_conversation
````

2. Create a virtual environment:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create `.env` file:

```env
GOOGLE_API_KEY=your_google_api_key
```

---

## ▶️ Usage

Run the server locally:

```bash
uvicorn server:app --reload --host 127.0.0.1 --port 8000
```

API will be available at: **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 📡 API Endpoints

### `GET /`

Health check:

```json
{ "message": "Career Conversation API is running 🚀" }
```

### `POST /upload_resume`

Upload candidate resume (PDF/DOCX).
Returns `candidate_id`, parsed fields, and starts interview.

### `POST /submit_missing_info`

Submit missing info (name, email, phone) if not extracted from resume.

### `POST /chat`

Send answer for the current question. Returns evaluation + next question or summary.

### `GET /summary/{candidate_id}`

Fetch candidate’s interview summary, score, and Q&A history.

### `GET /candidates`

List all candidates sorted by score.

---

## 🛠 Tech Stack

* [Python 3.10+](https://www.python.org/)
* [FastAPI](https://fastapi.tiangolo.com/) – backend framework
* [Uvicorn](https://www.uvicorn.org/) – ASGI server
* [OpenAI-compatible Google Gemini API](https://ai.google.dev/)
* [pdfplumber](https://pypi.org/project/pdfplumber/) – PDF parsing
* [python-docx](https://pypi.org/project/python-docx/) – DOCX parsing
* [dotenv](https://pypi.org/project/python-dotenv/) – environment management

---

## 📦 Requirements

See `requirements.txt`:

```txt
fastapi>=0.111.0
uvicorn[standard]>=0.30.0
python-multipart>=0.0.9
python-dotenv>=1.0.0
openai>=1.0.0
pdfplumber>=0.11.0
python-docx>=1.1.0
```

---

## 🔮 To-Do

* [ ] Replace JSON persistence with SQLite/Postgres
* [ ] Add authentication for endpoints
* [ ] Add proper unit tests (pytest + httpx)
* [ ] Deploy on cloud (Render/Heroku/Cloud Run)

---
