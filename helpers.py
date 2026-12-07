
from urllib.parse import urlparse, parse_qs


# ==========================================
# YOUTUBE URL VALIDATION
# ==========================================

def youtube_id(url):

    if not url:
        return None

    try:
        parsed = urlparse(url.strip())
        host = parsed.netloc.lower().removeprefix("www.")

        video_id = None

        if host in (
            "youtube.com",
            "m.youtube.com",
            "youtube-nocookie.com"
        ):

            if parsed.path == "/watch":
                video_id = parse_qs(
                    parsed.query
                ).get("v", [None])[0]

            elif parsed.path.startswith("/shorts/"):
                video_id = parsed.path.split("/shorts/")[1].split("/")[0]

            elif parsed.path.startswith("/embed/"):
                video_id = parsed.path.split("/embed/")[1].split("/")[0]

        elif host == "youtu.be":
            video_id = parsed.path.strip("/").split("/")[0]

        if video_id and len(video_id) == 11:
            return video_id

        return None

    except Exception:
        return None


# ==========================================
# QUIZ VALIDATION
# ==========================================

def validate_quiz(questions, problem=None):

    good_questions = []
    problems = []

    if not isinstance(questions, list):
        return [], ["Quiz response is not a list of questions."]

    for i, question in enumerate(questions, start=1):

        if not isinstance(question, dict):
            problems.append(f"Question {i} is not a valid object.")
            continue

        text = question.get("question")
        options = question.get("options")
        correct_idx = question.get("correct_index")

        if not isinstance(text, str) or not text.strip():
            problems.append(f"Question {i} has no question text.")
            continue

        if not isinstance(options, list) or len(options) != 4:
            problems.append(
                f"Question {i} does not have exactly 4 options."
            )
            continue

        if not all(
            isinstance(opt, str) and opt.strip()
            for opt in options
        ):
            problems.append(
                f"Question {i} has an empty or invalid option."
            )
            continue

        unique_options = {
            opt.strip().casefold() for opt in options
        }

        if len(unique_options) != 4:
            problems.append(f"Question {i} has duplicate options.")
            continue

        if (
            not isinstance(correct_idx, int)
            or isinstance(correct_idx, bool)
            or not 0 <= correct_idx < 4
        ):
            problems.append(
                f"Question {i} has an invalid correct answer index."
            )
            continue

        question["explanation"] = question.get("explanation", "")
        good_questions.append(question)

    return good_questions, problems


# ==========================================
# QUIZ GRADING
# ==========================================



def grade_quiz(questions, answers):

    score = 0
    results = []

    for question, answer in zip(questions, answers):

        correct_idx = question["correct_index"]
        correct_answer = question["options"][correct_idx]

        # Accept either an option index or option text.
        if isinstance(answer, int) and not isinstance(answer, bool):
            is_correct = answer == correct_idx
        else:
            is_correct = (
                isinstance(answer, str)
                and answer.strip() == correct_answer.strip()
            )

        if is_correct:
            score += 1

        results.append({
            "question": question["question"],
            "your_answer": answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question.get("explanation", "")
        })

    return score, results


# ==========================================
# FRIENDLY ERROR MESSAGES
# ==========================================

def friendly_error(error):

    message = str(error).lower()

    if any(word in message for word in [
        "429", "quota", "resource_exhausted", "rate limit"
    ]):
        return "Gemini API limit reached. Please wait and try again."

    if any(word in message for word in [
        "403", "401", "api key", "permission", "unauthorized"
    ]):
        return "Gemini API key is invalid or does not have permission."

    if any(word in message for word in [
        "youtube", "video", "not found", "private", "unlisted"
    ]):
        return (
            "Could not process this video. "
            "Check that the YouTube video is public and accessible."
        )

    if any(word in message for word in [
        "timeout", "timed out"
    ]):
        return (
            "Video analysis took too long. "
            "Try again or use a shorter public lecture."
        )

    return f"Something went wrong: {error}"


# ==========================================
# API USAGE SUMMARY
# ==========================================


def summarise_log(log):

    total_calls = len(log)
    total_tokens = 0
    total_seconds = 0.0

    for entry in log:

        total_tokens += (
            entry.get("input_tokens", 0)
            + entry.get("output_tokens", 0)
        )

        total_seconds += entry.get("seconds", 0)

    return (
        total_calls,
        round(total_seconds, 2),
        total_tokens
    )
