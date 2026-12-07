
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


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="LectureLab",
    page_icon="🎓",
    layout="wide"
)
# ==========================================
# BACKGROUND IMAGE
# ==========================================
import base64

def get_base64_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()

background = get_base64_image("assets/study_background.jpg")

st.markdown(f"""
<style>

.stApp {{
    background:
        linear-gradient(
            rgba(10, 20, 40, 0.72),
            rgba(10, 20, 40, 0.85)
        ),
        url("data:image/jpeg;base64,{background}");

    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}}

[data-testid="stSidebar"] {{
    background-color: #101D35;
}}

h1, h2, h3 {{
    color: #F2B66D !important;
}}

</style>
""", unsafe_allow_html=True)
# ==========================================
# SESSION STATE
# ==========================================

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

    keys = [
        "link",
        "url_input",
        "notes",
        "cards",
        "card_pos",
        "flipped",
        "quiz",
        "quiz_problems",
        "quiz_submitted",
        "quiz_results",
        "log"
    ]

    for key in keys:
        st.session_state.pop(key, None)

    # Clear previous quiz radio selections.
    for key in list(st.session_state.keys()):
        if key.startswith("q_"):
            st.session_state.pop(key, None)


def flip_card():
    st.session_state.flipped = not st.session_state.flipped


def next_card():
    st.session_state.card_pos += 1
    st.session_state.flipped = False


def previous_card():
    st.session_state.card_pos -= 1
    st.session_state.flipped = False


def reset_quiz():

    for key in list(st.session_state.keys()):
        if key.startswith("q_"):
            st.session_state.pop(key, None)

    st.session_state.quiz_submitted = False
    st.session_state.quiz_results = None


# ==========================================
# CACHE LECTURE NOTES
# ==========================================

@st.cache_data(show_spinner=False, ttl=86400)
def cached_lecture_notes(url, level, language):

    client = get_client()
    temporary_log = []

    notes = extract_notes(
        client,
        url,
        level,
        language,
        temporary_log
    )

    return notes, temporary_log


# ==========================================
# FLASHCARDS
# ==========================================

def show_flashcards(client, count, language):

    cards = st.session_state.cards

    if cards is None:

        if st.button("Generate Flashcards", type="primary"):

            try:
                with st.spinner("Creating your flashcards..."):

                    cards = make_flashcards(
                        client,
                        st.session_state.notes,
                        count,
                        language,
                        st.session_state.log
                    )

                if not cards:
                    st.warning("No flashcards were generated.")
                    return

                st.session_state.cards = cards
                st.session_state.card_pos = 0
                st.session_state.flipped = False

                st.rerun()

            except Exception as error:
                st.error(friendly_error(error))

        return

    if not cards:
        st.warning("No flashcards available.")
        return

    idx = st.session_state.card_pos % len(cards)
    card = cards[idx]

    side = (
        "ANSWER"
        if st.session_state.flipped
        else "QUESTION"
    )

    content = (
        card.get("back", "")
        if st.session_state.flipped
        else card.get("front", "")
    )

    st.caption(
        f"Card {idx + 1} of {len(cards)} · {side}"
    )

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


# ==========================================
# QUIZ
# ==========================================

def show_quiz_tab(client, count, language):

    if st.session_state.quiz is None:

        if st.button("Generate Quiz", type="primary"):

            try:
                with st.spinner("Generating quiz questions..."):

                    questions = make_quiz(
                        client,
                        st.session_state.notes,
                        count,
                        language,
                        st.session_state.log
                    )

                # CHANGED: Supply the problems list.
                problems = []

                valid_questions, problems = validate_quiz(
                    questions,
                    problems
                )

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
            f"{len(st.session_state.quiz_problems)} "
            "question(s) were skipped."
        )

    
    with st.form("quiz_form"):

        for i, question in enumerate(questions):

            st.markdown(
                f"**{i + 1}. {question['question']}**"
            )

            st.radio(
                label=f"Question {i + 1}",
                options=question["options"],
                index=None,
                key=f"q_{i}"
            )

        submitted = st.form_submit_button(
            "Submit Answers"
        )

    
    if submitted:

        selected_answers = [
            st.session_state.get(f"q_{i}")
            for i in range(len(questions))
        ]

        # Convert selected option text into its index.
        answers = []

        for question, selected in zip(
            questions,
            selected_answers
        ):

            if selected is None:
                answers.append(None)
            else:
                answers.append(
                    question["options"].index(selected)
                )

        
        score, results = grade_quiz(
            questions,
            answers
        )

        st.session_state.quiz_results = {
            "results": results,
            "score": score,
            "total": len(questions)
        }

        st.session_state.quiz_submitted = True

    
    if st.session_state.quiz_submitted:

        result_data = st.session_state.quiz_results

        for i, result in enumerate(result_data["results"]):

            if result["is_correct"]:

                st.success(
                    f"Question {i + 1}: Correct!"
                )

            else:

                st.error(
                    f"Question {i + 1}: Incorrect. "
                    f"Correct answer: {result['correct_answer']}"
                )

            if result.get("explanation"):
                st.caption(result["explanation"])

        score = result_data["score"]
        total = result_data["total"]

        percentage = (
            round(score / total * 100)
            if total else 0
        )

        st.metric(
            "Your score",
            f"{score} / {total} · {percentage}%"
        )

        st.button(
            "Retake Quiz",
            on_click=reset_quiz
        )


# ==========================================
# API USAGE
# ==========================================

def show_usage_tab():

    if not st.session_state.log:
        st.info("No AI calls yet.")
        return

    total_calls, total_tokens, total_seconds = (
        summarise_log(st.session_state.log)
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("API Calls", total_calls)
    col2.metric("Total Tokens", total_tokens)
    col3.metric("Total Seconds", total_seconds)

    st.subheader("API Usage Details")

    st.dataframe(
        pd.DataFrame(st.session_state.log),
        use_container_width=True
    )


# ==========================================
# MAIN APPLICATION
# ==========================================

def main():

    init_state()

    st.title("🎓 LectureLab")

    st.write(
        "Convert YouTube lectures into notes, "
        "flashcards and quizzes with AI."
    )

    try:
        client = get_client()

    except Exception as error:
        st.error(friendly_error(error))
        st.stop()

    if client is None:
        st.error(
            "Gemini API key is missing. "
            "Add GEMINI_API_KEY to Streamlit Secrets."
        )
        st.stop()

    # ======================================
    # SIDEBAR
    # ======================================

    with st.sidebar:

        st.header("Study Preferences")

        language = st.selectbox(
            "Select Language",
            LANGUAGES
        )

        level = st.selectbox(
            "Select Difficulty Level",
            LEVELS
        )

        card_count = st.slider(
            "Number of Flashcards",
            min_value=5,
            max_value=20,
            value=10
        )

        quiz_count = st.slider(
            "Number of Quiz Questions",
            min_value=5,
            max_value=20,
            value=10
        )

        st.button(
            "NEW VIDEO",
            on_click=reset_state,
            use_container_width=True
        )

    # ======================================
    # VIDEO INPUT SCREEN
    # ======================================

    
    if st.session_state.notes is None:

        st.subheader("Enter a YouTube Lecture")

        with st.form("build_study_kit_form"):

            url = st.text_input(
                "YouTube Video URL",
                key="url_input",
                placeholder="Paste your YouTube lecture link"
            )

            build_button = st.form_submit_button(
                "Build Study Kit",
                type="primary"
            )

        if build_button:

            video_id = youtube_id(url)

            if not video_id:
                st.error("Please enter a valid YouTube URL.")
                st.stop()

            clean_url = (
                f"https://www.youtube.com/watch?v={video_id}"
            )

            try:

                with st.status(
                    "Preparing your Study Kit...",
                    expanded=True
                ) as status:

                    st.write("Connecting to Gemini AI...")

                    st.write(
                        "Analysing your YouTube lecture..."
                    )

                    notes, usage_log = cached_lecture_notes(
                        clean_url,
                        level,
                        language
                    )

                    if not notes:
                        raise ValueError(
                            "Gemini returned empty lecture notes."
                        )

                    st.session_state.link = clean_url
                    st.session_state.notes = notes
                    st.session_state.log.extend(usage_log)

                    st.session_state.cards = None
                    st.session_state.quiz = None
                    st.session_state.card_pos = 0
                    st.session_state.flipped = False
                    st.session_state.quiz_submitted = False
                    st.session_state.quiz_results = None

                    status.update(
                        label="Your lecture analysis is complete!",
                        state="complete",
                        expanded=False
                    )

                st.rerun()

            except Exception as error:
                st.error(
                    f"Lecture processing failed: "
                    f"{friendly_error(error)}"
                )

        
        st.stop()

    # ======================================
    # DISPLAY GENERATED STUDY KIT
    # ======================================

    left, right = st.columns(2)

    with left:
        st.video(st.session_state.link)

    with right:

        notes = st.session_state.notes

        st.subheader(
            notes.get("title", "Lecture Notes")
        )

        st.write(
            notes.get("summary", "")
        )

    st.divider()

    tab_notes, tab_cards, tab_quiz, tab_usage = st.tabs([
        "📚 Notes",
        "🗂️ Flashcards",
        "📝 Quiz",
        "📊 Usage"
    ])

    # ======================================
    # NOTES TAB
    # ======================================

    with tab_notes:

        st.header("Lecture Notes")

        for chapter in notes.get("chapters", []):

            st.subheader(
                f"{chapter.get('start', '')} — "
                f"{chapter.get('heading', '')}"
            )

            for point in chapter.get("key_points", []):
                st.write(f"• {point}")

        st.subheader("Key Terms")

        for term in notes.get("key_terms", []):

            st.markdown(
                f"**{term.get('term', '')}:** "
                f"{term.get('definition', '')}"
            )

    # ======================================
    # FLASHCARDS TAB
    # ======================================

    with tab_cards:

        show_flashcards(
            client,
            card_count,
            language
        )

    # ======================================
    # QUIZ TAB
    # ======================================

    with tab_quiz:

        show_quiz_tab(
            client,
            quiz_count,
            language
        )

    # ======================================
    # USAGE TAB
    # ======================================

    with tab_usage:

        show_usage_tab()


if __name__ == "__main__":
    main()
