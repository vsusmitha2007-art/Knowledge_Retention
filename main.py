from fastapi import FastAPI, HTTPException
from .gemini import AIError
from .quiz import make_quiz
from .retention import analyze
from .schemas import AnalyzeRequest, QuizRequest

app = FastAPI(title="Knowledge Retention Predictor")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze_route(req: AnalyzeRequest):
    return analyze(req.topics)


@app.post("/quiz")
def quiz_route(req: QuizRequest):
    try:
        return make_quiz(req.topic, req.difficulty)
    except AIError as e:
        raise HTTPException(502, str(e))
