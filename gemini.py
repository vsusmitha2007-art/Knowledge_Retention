import os
from functools import lru_cache
from dotenv import load_dotenv
from google import genai

load_dotenv()


class AIError(Exception):
    pass


@lru_cache
def client():
    # Reads GEMINI_API_KEY, or the Vertex AI variables, from the environment
    return genai.Client()


def generate(prompt, schema):
    try:
        response = client().models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=prompt,
            config={"response_mime_type": "application/json", "response_schema": schema},
        )
        return schema.model_validate_json(response.text)
    except Exception as e:
        raise AIError(f"Gemini request failed: {type(e).__name__}: {e}") from e
