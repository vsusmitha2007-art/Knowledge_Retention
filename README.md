# AI Knowledge Retention and Personalized Learning Predictor

## Run
    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env               # Windows: copy .env.example .env  (then add your key)
    python check_gemini.py             # confirms Gemini connectivity
    uvicorn backend.main:app --reload  # terminal 1
    streamlit run frontend/app.py      # terminal 2
    python -m pytest                   # tests, no key needed

## Architecture
Streamlit -> FastAPI -> retention engine and quiz generator -> Gemini

## How prediction works
R = exp(-days / S), where S (stability) grows with quiz score and revision count and
shrinks with difficulty. Below 70% the topic is due. These weights are our own
assumptions, not a trained or validated ML model. Gemini writes the advice and quizzes.

## Milestones
1. Setup: requirements, .env, check_gemini.py
2. Intelligence: backend/retention.py, backend/quiz.py
3. API: backend/main.py, backend/schemas.py
4. UI: frontend/app.py
5. Testing and deployment: tests/, Dockerfile

## Deploy to Cloud Run (demo only)
    gcloud run deploy retention --source . --region asia-south1 --set-env-vars GEMINI_API_KEY=YOUR_KEY
Use Secret Manager for the key in real use. The app is single-user: data.json is shared
by all visitors and is lost when the container restarts. Keep the service private
(do not allow unauthenticated access) so others cannot spend your API quota.

## AI ethics
Topic data is sent to Google's API, so do not enter personal details. AI quiz answers can
be wrong: check them against course material. Structure is validated, facts are not.

## Future work
User login, database (Firestore), fitting the curve to real learner data, reminders.
