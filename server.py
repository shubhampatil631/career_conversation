from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import uuid
import traceback

from src.tools import (
    candidates,
    parse_resume,
    save_candidates_to_file,
    load_candidates_from_file,
)
from src.chat_agent import InterviewAgent

# Load candidates from file at startup
load_candidates_from_file()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = InterviewAgent()


@app.get("/")
def read_root():
    return {"message": "Career Conversation API is running 🚀"}


@app.post("/upload_resume")
async def upload_resume(file: UploadFile):
    try:
        parsed = parse_resume(file)
        candidate_id = str(uuid.uuid4())
        candidates[candidate_id] = {
            "id": candidate_id,
            "resume": parsed,
            "messages": [],
            "score": 0.0,
            "current_question": 0,
            "finished": False,
        }

        missing_fields = [f for f in ["name", "email", "phone"] if not parsed.get(f)]
        save_candidates_to_file()

        if missing_fields:
            return {
                "candidate_id": candidate_id,
                "missing_fields": missing_fields,
                "message": f"Please provide the following information: {', '.join(missing_fields)}",
                "resume": parsed,
                "messages": candidates[candidate_id]["messages"],
            }

        messages = agent.start_interview(candidates[candidate_id])
        save_candidates_to_file()
        return {
            "candidate_id": candidate_id,
            **parsed,
            "messages": messages,
            "first_question": messages[0]["question"] if messages else None,
        }
    except Exception as e:
        traceback.print_exc()
        return {"error": str(e)}


@app.post("/submit_missing_info")
async def submit_missing_info(
    candidate_id: str = Form(...),
    name: str = Form(None),
    email: str = Form(None),
    phone: str = Form(None),
):
    if candidate_id not in candidates:
        return {"error": "Candidate not found"}

    candidate = candidates[candidate_id]
    if name:
        candidate["resume"]["name"] = name
    if email:
        candidate["resume"]["email"] = email
    if phone:
        candidate["resume"]["phone"] = phone

    missing_fields = [f for f in ["name", "email", "phone"] if not candidate["resume"].get(f)]
    save_candidates_to_file()

    if missing_fields:
        return {
            "candidate_id": candidate_id,
            "missing_fields": missing_fields,
            "message": f"Still missing: {', '.join(missing_fields)}",
            "resume": candidate["resume"],
            "messages": candidate["messages"],
        }

    if candidate.get("current_question", 0) == 0:
        messages = agent.start_interview(candidate)
        save_candidates_to_file()
        return {
            "candidate_id": candidate_id,
            "resume": candidate["resume"],
            "messages": messages,
            "first_question": messages[0]["question"] if messages else None,
        }

    save_candidates_to_file()
    return {"message": "All info submitted. Continue interview.", "messages": candidate["messages"]}


@app.post("/chat")
async def chat(candidate_id: str = Form(...), answer: str = Form(...)):
    if candidate_id not in candidates:
        return {"error": "Candidate not found"}

    candidate = candidates[candidate_id]
    response = agent.process_answer(candidate, answer, all_candidates=candidates)
    save_candidates_to_file()
    return response


@app.get("/summary/{candidate_id}")
def summary(candidate_id: str):
    if candidate_id not in candidates:
        return {"error": "Candidate not found"}
    candidate = candidates[candidate_id]
    return {
        "id": candidate_id,
        "name": candidate["resume"].get("name"),
        "email": candidate["resume"].get("email"),
        "phone": candidate["resume"].get("phone"),
        "score": candidate.get("score"),
        "finished": candidate.get("finished"),
        "messages": candidate.get("messages"),
        "summary": candidate.get("summary"),
    }


@app.get("/candidates")
def get_all_candidates():
    return sorted(
        [c for c in candidates.values()],
        key=lambda x: x.get("score", 0.0),
        reverse=True,
    )


if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
