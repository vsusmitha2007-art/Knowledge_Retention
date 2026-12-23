from datetime import date
from pydantic import BaseModel, Field, field_validator


class Topic(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    difficulty: int = Field(ge=1, le=5)
    last_revised: date
    quiz_score: float = Field(ge=0, le=100)
    revisions: int = Field(default=1, ge=0, le=100)

    @field_validator("name")
    @classmethod
    def clean(cls, v):
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Topic name is too short")
        return v

    @field_validator("last_revised")
    @classmethod
    def not_future(cls, v):
        if v > date.today():
            raise ValueError("Last revised date cannot be in the future")
        return v


class AnalyzeRequest(BaseModel):
    topics: list[Topic] = Field(min_length=1, max_length=30)


class Advice(BaseModel):
    topic: str
    recommendation: str
    technique: str


class AdviceList(BaseModel):
    items: list[Advice]


class QuizRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=100)
    difficulty: int = Field(default=3, ge=1, le=5)


class Question(BaseModel):
    question: str
    options: list[str]
    answer_index: int
    explanation: str


class Quiz(BaseModel):
    questions: list[Question]
