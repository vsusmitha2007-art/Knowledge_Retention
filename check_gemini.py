from pydantic import BaseModel
from backend.gemini import generate


class Ping(BaseModel):
    reply: str


print(generate("Reply with the word ready.", Ping).reply)
