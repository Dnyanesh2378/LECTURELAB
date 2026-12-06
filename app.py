import streamlit as st

from gemini_client import extract_notes, get_client, make_flashcards, make_quiz
from helpers import validate_quiz, youtube_id , summarise_log,friendly_error
import pandas as pd


st.set_page_config(page_title="Lecture Lab", page_icon="🎓", layout="wide")
def init_state():
    init_default = {
        "link":None,
        "notes":None,
        "cards":None,
        "cards_pos":0,
        "flipped":False,
        "quiz":None,
        "quiz_problems":[],
        "quiz_submitted":False,
        "log":[],

    }
    for key , value in init_default.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy()
client=get_client()
ch1 = st.selectbox('Select language:', ['English', 'Hindi', 'Hinglish'])
ch2 = st.selectbox('Select level:', ['Beginner', 'Intermediate', 'Advanced'])
ch3 = st.slider('Select no. of flashcards:',min_value=5,max_value=20,default=10,step=1)


def reset_state():
    init_default = {
            "link":None,
            "notes":None,
            "cards":None,
            "cards_pos":0,
            "flipped":False,
            "quiz":None,
            "quiz_problems":[],
            "quiz_submitted":False,
            "log":[],
    
        }
    for key , value in init_default.items():
        st.session_state[key] = value.copy()
    st.rerun()
video_button = st.button("NEW VIDEO")
if video_button:
    reset_state()

def show_input_screen(client,level,language):
    st.text_input("Enter the YouTube video URL:", key="link")
    study_button = st.button("Build Study Kit")
    if study_button:
        if client == None:
            st.error("API key missing. Add GEMINI_API_KEY to your .env file.")
            st.stop()
        id = youtube_id()
        if id == None:
            st.error("That doesn't look like a YouTube video link.")
            st.stop()
        clean_link = f"https://www.youtube.com/watch?v={id}"
        st.session_state.link = clean_link
        st.spinner("Watching the lecture...")
        st.session_state.notes = extract_notes()
        st.rerun()


if st.session_state.notes == None:
    show_input_screen(client,ch2,ch1)
else:
    left,right= st.columns(2)
    with left:
        st.video(st.session_state.link)
    with right:
        notes = st.session_state.notes
        st.subheader(notes["title"])
        st.write(notes["summary"])
    tab_cards , tab_quiz , tab_usage = st.tabs(["Flashcards","Quiz","Usage"])


def flip_card():
    st.session_state.flipped = not st.session_state.flipped

def next_card():
    st.session_state.cards_pos += 1
    st.session_state.flipped = False

def show_flashcards(client,count,language):
   if "cards" not in st.session_state:
        st.session_state.cards = None
   if "card_pos" not in st.session_state:
        st.session_state.card_pos = 0
   if "flipped" not in st.session_state:
        st.session_state.flipped = False

   cards = st.session_state.cards

    # Step 1: If cards is None, show the Generate button
   if cards is None:
        if st.button("Generate flashcards"):
            with st.spinner("Generating flashcards..."):
                st.session_state.cards = make_flashcards(
                    client,
                    st.session_state.notes,
                    count,
                    language,
                    st.session_state.log,
                )
                st.session_state.card_pos = 0
                st.session_state.flipped = False
            st.rerun()
        return

    # Step 2: Pick the card with modulo so it loops back after the last card
   idx = st.session_state.card_pos % len(cards)
   card = cards[idx]

    # Step 3: Show the front or back depending on flipped
   flipped = st.session_state.flipped
   side = "ANSWER" if flipped else "QUESTION"
   content = card["back"] if flipped else card["front"]

   st.caption(f"Card {idx + 1} of {len(cards)} · {side}")
   with st.container(border=True):
        st.markdown(f"### {content}")

    # Step 4: Two buttons in a row with on_click callbacks
   col1, col2 = st.columns(2)
   col1.button("Flip", on_click=flip_card, use_container_width=True)
   col2.button("Next", on_click=next_card, use_container_width=True)
        

def show_quiz_tab(client,count,language):    #show_quiz remaining
    st.button("Generate Quiz")
    Quiz_making = make_quiz(client,st.session_state.notes,count,language,st.session_state.log)
    result = validate_quiz(Quiz_making)
    quiz = validate_quiz()[0]
    quiz_problems = validate_quiz()[1]
    st.rerun()
    if quiz_problems != []:
        st.warning(f" len{st.session_state.quiz_problems} questions are dropped!!")
    questions = st.session_state.quiz
    with st.form("quiz_form"):
            for i, q in enumerate(questions):
             st.markdown(f"**{i + 1}. {q['question']}**")
             st.radio(
                label=f"Question {i + 1}",
                options=q["options"],
                index=None,
                key=f"q_{i}",
                
            )

             submitted = st.form_submit_button("Submit answers")

    # 4. Mark quiz as submitted
    if submitted:
        st.session_state.quiz_submitted = True

    # 5 & 6. Grade answers, display per-question feedback, and show overall metric
    if st.session_state.quiz_submitted:
        user_answers = [st.session_state.get(f"q_{i}") for i in range(len(questions))]
        results, score, total = grade_quiz(questions, user_answers)

        for i, res in enumerate(results):
            if res["is_correct"]:
                st.success(f"**Q{i + 1}: Correct!**")
            else:
                st.error(
                    f"**Q{i + 1}: Wrong.** Correct answer: **{res['correct_answer']}**\n\n"
                    f"{res['explanation']}"
                )

        pct = round((score / total) * 100) if total else 0
        st.metric(label="Score", value=f"{score} / {total} · {pct}%")

        # 7. Reset submission state and clear all radio keys on Retake
        if st.button("Retake quiz"):
            st.session_state.quiz_submitted = False
            for i in range(len(questions)):
                st.session_state.pop(f"q_{i}", None)
            st.rerun()



try:
    pass
except Exception as e:
    st.error(friendly_error(e))
























def show_usage_tab():
    if not st.session_state.log:
        st.info('No AI calls yet..')
    total_calls , total_tokens , total_seconds = summarise_log(st.session_state.log)
    col1 , col2 , col3 = st.columns(3)
    st.subheader("Use of API and details")
    with col1 :
        st.metric( "API calls",total_calls)
    with col2:
        st.metric("Total tokens",total_tokens)
    with col3:
        st.metric("Total seconds",total_seconds)
    st.dataframe(pd.DataFrame(st.session_state.log),use_container_width=True)







