from datetime import date, timedelta
from fastapi.testclient import TestClient
from backend import quiz, retention
from backend.gemini import AIError
from backend.main import app
from backend.schemas import Question, Quiz, Topic

api = TestClient(app)


def topic(days):
    return Topic(name="Trees", difficulty=3, quiz_score=60,
                 last_revised=date.today() - timedelta(days=days))


def test_retention_falls_with_time():
    assert retention.assess(topic(0))["risk"] == "Low"
    assert retention.assess(topic(60))["risk"] == "High"


def test_future_date_rejected():
    body = topic(0).model_dump(mode="json")
    body["last_revised"] = "2999-01-01"
    assert api.post("/analyze", json={"topics": [body]}).status_code == 422


def test_analysis_survives_ai_failure(monkeypatch):
    def fail(*_):
        raise AIError("down")
    monkeypatch.setattr(retention, "generate", fail)
    assert retention.analyze([topic(5)])["warning"] == "down"


def fake(n):
    return Quiz(questions=[Question(question=f"Q{i}", options=list("abcd"),
                answer_index=0, explanation="x") for i in range(n)])


def test_quiz_needs_exactly_ten(monkeypatch):
    monkeypatch.setattr(quiz, "generate", lambda *_: fake(10))
    assert len(api.post("/quiz", json={"topic": "Trees"}).json()["questions"]) == 10
    monkeypatch.setattr(quiz, "generate", lambda *_: fake(9))
    assert api.post("/quiz", json={"topic": "Trees"}).status_code == 502
