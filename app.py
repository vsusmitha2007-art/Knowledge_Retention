import json
import os
from datetime import date
from pathlib import Path
import pandas as pd
import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
STORE = Path("data.json")
st.set_page_config(page_title="Retention Predictor", page_icon="🧠", layout="wide")


def save():
    STORE.write_text(json.dumps({k: st.session_state[k] for k in ("topics", "history")}))


def post(path, body):
    try:
        r = requests.post(API + path, json=body, timeout=120)
        if r.ok:
            return r.json()
        st.error(f"Request failed: {r.json().get('detail', r.text)}")
    except (requests.RequestException, ValueError) as e:
        st.error(f"Cannot reach the backend. Is it running? ({e})")


if "topics" not in st.session_state:
    data = json.loads(STORE.read_text()) if STORE.exists() else {}
    st.session_state.topics = data.get("topics", {})
    st.session_state.history = data.get("history", [])
topics = st.session_state.topics

st.title("Knowledge Retention Predictor")
add, insights, quiz_tab, progress = st.tabs(["Topics", "Retention", "Quiz", "Progress"])

with add:
    with st.form("add", clear_on_submit=True):
        name = st.text_input("Topic")
        difficulty = st.slider("Difficulty", 1, 5, 3)
        last = st.date_input("Last revised", date.today(), max_value=date.today())
        score = st.number_input("Latest quiz score (%)", 0, 100, 60)
        count = st.number_input("Times revised", 0, 100, 1)
        if st.form_submit_button("Save topic"):
            if len(name.strip()) < 2:
                st.error("Enter a topic name of at least 2 characters.")
            else:
                topics[name.strip()] = dict(name=name.strip(), difficulty=difficulty,
                    last_revised=last.isoformat(), quiz_score=score, revisions=count)
                st.session_state.pop("analysis", None)
                save()
    if topics:
        st.dataframe(pd.DataFrame(topics.values()), hide_index=True)
        gone = st.selectbox("Remove a topic", list(topics))
        if st.button("Remove topic"):
            del topics[gone]
            st.session_state.pop("analysis", None)
            save()
            st.rerun()

with insights:
    if not topics:
        st.info("Add a topic first.")
    elif st.button("Analyze retention"):
        with st.spinner("Analyzing..."):
            st.session_state.analysis = post("/analyze", {"topics": list(topics.values())[:30]})
    result = st.session_state.get("analysis")
    if result:
        if result["warning"]:
            st.warning("AI advice unavailable, showing basic advice. " + result["warning"])
        st.bar_chart(pd.DataFrame(result["results"]).set_index("topic")["retention"])
        for r in result["results"]:
            icon = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}[r["risk"]]
            with st.expander(f"{icon} {r['topic']}: {r['retention']}% ({r['risk']} risk)"):
                st.write(f"**Revise by:** {r['forgetting_date']}")
                st.write(f"**Schedule:** {', '.join(r['schedule'])}")
                st.write(f"**{r['technique']}:** {r['recommendation']}")

with quiz_tab:
    if not topics:
        st.info("Add a topic first.")
    else:
        chosen = st.selectbox("Quiz topic", list(topics))
        if st.button("Generate quiz"):
            with st.spinner("Writing 10 questions..."):
                new = post("/quiz", {"topic": chosen, "difficulty": topics[chosen]["difficulty"]})
            if new:
                st.session_state.quiz = dict(topic=chosen, questions=new["questions"], done=False,
                    id=st.session_state.get("quiz", {}).get("id", 0) + 1)
    quiz = st.session_state.get("quiz")
    if quiz:
        st.subheader(quiz["topic"])
        answers = [st.radio(f"{i + 1}. {q['question']}", range(4), index=None,
                            format_func=lambda j, q=q: q["options"][j],
                            key=f"q{quiz['id']}_{i}", disabled=quiz["done"])
                   for i, q in enumerate(quiz["questions"])]
        if not quiz["done"] and st.button("Submit answers"):
            if None in answers:
                st.warning("Answer all 10 questions first.")
            else:
                quiz["done"] = True
                quiz["score"] = 10 * sum(a == q["answer_index"] for a, q in zip(answers, quiz["questions"]))
                st.session_state.history.append(
                    dict(date=date.today().isoformat(), topic=quiz["topic"], score=quiz["score"]))
                if quiz["topic"] in topics:
                    t = topics[quiz["topic"]]
                    t.update(quiz_score=quiz["score"], last_revised=date.today().isoformat(),
                             revisions=min(t["revisions"] + 1, 100))
                st.session_state.pop("analysis", None)
                save()
                st.rerun()
        if quiz["done"]:
            st.success(f"Score: {quiz['score']}%")
            for i, q in enumerate(quiz["questions"]):
                st.write(f"{i + 1}. **{q['options'][q['answer_index']]}**. {q['explanation']}")

with progress:
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        df["attempt"] = range(1, len(df) + 1)
        st.line_chart(df, x="attempt", y="score", color="topic")
        st.dataframe(df, hide_index=True)
    else:
        st.info("Take a quiz to start tracking progress.")
