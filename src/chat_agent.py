import re
import traceback
from typing import Dict
from src.tools import QUESTION_DIFFICULTY, openai, save_candidates_to_file


class InterviewAgent:
    def __init__(self):
        self.questions_cache: Dict[str, list] = {}

    def generate_question(self, difficulty: str) -> str:
        messages = [
            {"role": "system", "content": "You are an expert Full Stack Developer interviewer."},
            {"role": "user", "content": f"Generate a {difficulty} level interview question for a Full Stack Developer (React/Node.js). Only return the question text."},
        ]
        try:
            response = openai.chat.completions.create(
                model="gemini-2.0-flash",
                messages=messages,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print("Error generating question:", e)
            return f"Sample {difficulty} question"

    def evaluate_answer(self, question: str, answer: str) -> float:
        messages = [
            {"role": "system", "content": "You are an expert Full Stack Developer interviewer."},
            {"role": "user", "content": (
                f"Evaluate the following candidate answer for the given question. "
                f"Score it out of 10 and return only the numeric score.\n\n"
                f"Question: {question}\nAnswer: {answer}\nScore (0-10):"
            )},
        ]
        try:
            response = openai.chat.completions.create(
                model="gemini-2.0-flash",
                messages=messages,
            )
            score_text = response.choices[0].message.content.strip()
            m = re.search(r"(\d+(\.\d+)?)", score_text)
            return float(m.group(1)) if m else 0.0
        except Exception as e:
            print("Error evaluating answer:", e)
            return 0.0

    def ensure_questions_for(self, candidate_id: str):
        if candidate_id not in self.questions_cache:
            self.questions_cache[candidate_id] = [
                self.generate_question(difficulty) for difficulty, _ in QUESTION_DIFFICULTY
            ]

    def start_interview(self, candidate: dict):
        cid = candidate["id"]
        self.ensure_questions_for(cid)

        candidate["messages"] = []
        candidate["current_question"] = 0
        candidate["score"] = 0.0
        candidate["finished"] = False

        difficulty, time_limit = QUESTION_DIFFICULTY[0]
        candidate["messages"].append({
            "question_no": 1,
            "difficulty": difficulty,
            "question": self.questions_cache[cid][0],
            "answer": None,
            "score": None,
            "time_limit": time_limit,
        })
        candidate["current_question"] = 1
        return candidate["messages"]

    def process_answer(self, candidate: dict, answer: str, all_candidates: dict = None) -> dict:
        try:
            idx = candidate.get("current_question", 0) - 1
            if 0 <= idx < len(self.questions_cache.get(candidate["id"], [])):
                prev_q = candidate["messages"][-1]
                prev_q["answer"] = answer
                prev_q["score"] = self.evaluate_answer(prev_q["question"], str(answer))
                candidate["score"] = candidate.get("score", 0.0) + prev_q["score"]

            if candidate["current_question"] >= len(QUESTION_DIFFICULTY):
                candidate["finished"] = True
                summary = "Candidate performed well."
                try:
                    messages_summary = [
                        {"role": "system", "content": "You are an expert interviewer."},
                        {"role": "user", "content": (
                            f"Summarize the candidate {candidate['resume'].get('name','')} interview performance in 2-3 sentences "
                            f"based on the following Q&A:\n" +
                            "\n".join([f"Q: {m['question']}\nA: {m.get('answer')}\nScore: {m.get('score')}" for m in candidate["messages"]])
                        )},
                    ]
                    response = openai.chat.completions.create(
                        model="gemini-2.0-flash",
                        messages=messages_summary,
                    )
                    summary = response.choices[0].message.content.strip()
                except Exception as e:
                    print("Error generating summary:", e)

                candidate["summary"] = summary
                if all_candidates is not None:
                    save_candidates_to_file()
                final_score = (candidate.get("score", 0.0) / len(QUESTION_DIFFICULTY)) if QUESTION_DIFFICULTY else 0.0
                return {
                    "message": "Interview completed! ✅",
                    "summary": summary,
                    "final_score": final_score,
                    "messages": candidate["messages"],
                    "finished": True,
                }

            cid = candidate["id"]
            difficulty, time_limit = QUESTION_DIFFICULTY[candidate["current_question"]]
            next_question = self.questions_cache[cid][candidate["current_question"]]
            candidate["current_question"] += 1

            candidate["messages"].append({
                "question_no": candidate["current_question"],
                "difficulty": difficulty,
                "question": next_question,
                "answer": None,
                "score": None,
                "time_limit": time_limit,
            })

            if all_candidates is not None:
                save_candidates_to_file()

            return {
                "message": next_question,
                "difficulty": difficulty,
                "time_limit": time_limit,
                "question_no": candidate["current_question"],
                "messages": candidate["messages"],
                "finished": False,
            }
        except Exception as e:
            traceback.print_exc()
            return {"error": str(e)}
