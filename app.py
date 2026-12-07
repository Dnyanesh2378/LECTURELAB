import streamlit as st
import pandas as pd

from gemini_client import (
    extract_notes,
    get_client,
    make_flashcards,
    make_quiz
)

from helpers import (
    validate_quiz,
    youtube_id,
    summarise_log,
    friendly_error,
    grade_quiz
)

from config import LANGUAGES, LEVELS



st.set_page_config(
    page_title="LectureLab",
    page_icon="🎓",
    layout="wide"
)
def init_state():
    defaults = {
        "link": "",
        "notes": None,
        "cards": None,
        "card_pos": 0,
        "flipped": False,
        "quiz": None,
        "quiz_problems": [],
        "quiz_submitted": False,
        "log": [],
        "quiz_results": None
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value



def reset_state():
    reset_keys = [
        "link","url_input", "notes", "cards", "card_pos", "flipped",
        "quiz", "quiz_problems", "quiz_submitted",
        "log", "quiz_results"
    ]

    for key in reset_keys:
        if key in st.session_state:
            del st.session_state[key]

    st.rerun()

def flip_card():
    st.session_state.flipped = not st.session_state.flipped

def next_card():
    st.session_state.card_pos += 1
    st.session_state.flipped = False


def previous_card():
    st.session_state.card_pos -= 1
    st.session_state.flipped = False

def show_flashcards(client, count, language):
    cards = st.session_state.cards

    if cards is None:
        if st.button("Generate flashcards"):
            try:
                with st.spinner("Generating flashcards..."):
                    cards = make_flashcards(
                        client,
                        st.session_state.notes,
                        count,
                        language,
                        st.session_state.log
                    )

                if not cards:
                    st.warning("No flashcards were generated.")
                else:
                    st.session_state.cards = cards
                    st.session_state.card_pos = 0
                    st.session_state.flipped = False
                    st.rerun()

            except Exception as error:
                st.error(friendly_error(error))

        return

    if not cards:
        st.warning("No flashcards are available.")
        return
    idx = st.session_state.card_pos % len(cards)
    card = cards[idx]

    side = "ANSWER" if st.session_state.flipped else "QUESTION"
    content = card["back"] if st.session_state.flipped else card["front"]

    st.caption(f"Card {idx + 1} of {len(cards)} · {side}")

    with st.container(border=True):
        st.markdown(f"### {content}")

    col1, col2, col3 = st.columns(3)

    col1.button(
        "Previous",
        on_click=previous_card,
        use_container_width=True
    )

    col2.button(
        "Flip",
        on_click=flip_card,
        use_container_width=True
    )

    col3.button(
        "Next",
        on_click=next_card,
        use_container_width=True
    )

def show_quiz_tab(client, count, language):
    if st.session_state.quiz is None:
        if st.button("Generate Quiz"):
            try:
                with st.spinner("Generating quiz..."):
                    questions = make_quiz(
                        client,
                        st.session_state.notes,
                        count,
                        language,
                        st.session_state.log
                    )

                valid_questions, problems = validate_quiz(questions)

                st.session_state.quiz = valid_questions
                st.session_state.quiz_problems = problems
                st.session_state.quiz_submitted = False
                st.session_state.quiz_results = None

                st.rerun()

            except Exception as error:
                st.error(friendly_error(error))

        return

    questions = st.session_state.quiz

    if not questions:
        st.warning("No valid quiz questions were generated.")
        if st.session_state.quiz_problems:
            st.write(st.session_state.quiz_problems)
        return

    if st.session_state.quiz_problems:
        st.warning(
            f"{len(st.session_state.quiz_problems)} question(s) were skipped."
        )
    with st.form("quiz_form"):
        for i, question in enumerate(questions):
            st.markdown(f"**{i + 1}. {question['question']}**")

            st.radio(
                label=f"Question {i + 1}",
                options=question["options"],
                index=None,
                key=f"q_{i}"
            )

        submitted = st.form_submit_button("Submit answers")

    if submitted:
        answers = [
            st.session_state.get(f"q_{i}")
            for i in range(len(questions))
        ]
    results, score, total = grade_quiz(questions, answers)

    st.session_state.quiz_results = {
            "results": results,
            "score": score,
            "total": total
        }
    st.session_state.quiz_submitted = True
    if st.session_state.quiz_submitted:
        result_data = st.session_state.quiz_results

        for i, result in enumerate(result_data["results"]):
            if result["is_correct"]:
                st.success(f"Question {i + 1}: Correct!")
            else:
                st.error(
                    f"Question {i + 1}: Incorrect. "
                    f"Correct answer: {result['correct_answer']}"
                )

            if result["explanation"]:
                st.caption(result["explanation"])

        score = result_data["score"]
        total = result_data["total"]
        percentage = round(score / total * 100) if total else 0

        st.metric(
            "Your score",
            f"{score} / {total} · {percentage}%"
        )

        if st.button("Retake quiz"):
            for i in range(len(questions)):
                st.session_state.pop(f"q_{i}", None)

            st.session_state.quiz_submitted = False
            st.session_state.quiz_results = None
            st.rerun()
def show_usage_tab():
    if not st.session_state.log:
        st.info("No AI calls yet.")
        return

    total_calls, total_tokens, total_seconds = summarise_log(
        st.session_state.log
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("API calls", total_calls)
    col2.metric("Total tokens", total_tokens)
    col3.metric("Total seconds", total_seconds)

    st.subheader("API usage details")
    st.dataframe(
        pd.DataFrame(st.session_state.log),
        use_container_width=True
    )

def main():
    init_state()

    st.title("🎓 LectureLab")
    st.write("Convert YouTube lectures into notes, flashcards, and quizzes.")

    client = get_client()

    if client is None:
        st.error(
            "Gemini API key missing. Add GEMINI_API_KEY to your .env file."
        )
        st.stop()

    with st.sidebar:
        st.header("Study preferences")

        language = st.selectbox(
            "Select language",
            LANGUAGES
        )

        level = st.selectbox(
            "Select difficulty level",
            LEVELS
        )

        card_count = st.slider(
            "Number of flashcards",
            min_value=5,
            max_value=20,
            value=10
        )

        quiz_count = st.slider(
            "Number of quiz questions",
            min_value=5,
            max_value=20,
            value=10
        )

        
        st.button("NEW VIDEO",on_click=reset_state,use_container_width=True)
        if st.session_state.notes is None:
         st.subheader("Enter a YouTube lecture")

        url = st.text_input(
            "YouTube video URL",
            key="url_input"
        )

        if st.button("Build Study Kit"):
            video_id = youtube_id(url)

            if not video_id:
                st.error("Please enter a valid YouTube video URL.")
                st.stop()

            clean_url = f"https://www.youtube.com/watch?v={video_id}"
            st.session_state.link = clean_url

            try:
                with st.spinner("Analyzing your lecture..."):
                    st.session_state.notes = extract_notes(
                        client,
                        clean_url,
                        level,
                        language,
                        st.session_state.log
                    )

                st.rerun()

            except Exception as error:
                st.error(friendly_error(error))

        st.stop()
    left, right = st.columns(2)

    with left:
        st.video(st.session_state.link)

    with right:
        notes = st.session_state.notes

        st.subheader(notes.get("title", "Lecture Notes"))
        st.write(notes.get("summary", ""))

    st.divider()
    tab_notes, tab_cards, tab_quiz, tab_usage = st.tabs([
        "Notes",
        "Flashcards",
        "Quiz",
        "Usage"
    ])

    with tab_notes:
        st.header("Lecture Notes")

        for chapter in st.session_state.notes.get("chapters", []):
            st.subheader(
                f"{chapter.get('start', '')} — {chapter.get('heading', '')}"
            )

            for point in chapter.get("key_points", []):
                st.write(f"• {point}")

        st.subheader("Key Terms")

        for term in st.session_state.notes.get("key_terms", []):
            st.markdown(
                f"**{term.get('term', '')}:** "
                f"{term.get('definition', '')}"
            )

    with tab_cards:
        show_flashcards(client, card_count, language)

    with tab_quiz:
        show_quiz_tab(client, quiz_count, language)

    with tab_usage:
        show_usage_tab()


if __name__ == "__main__":
    main()

