
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import (
    MODEL,
    NOTES_SCHEMA,
    NOTES_PROMPT,
    Flashcard_schema,
    Flashcard_prompt,
    Quiz_Schema,
    Quiz_prompt
)


# ==========================================
# 1. CREATE GEMINI CLIENT
# ==========================================

def get_client():

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    # Support Streamlit Cloud Secrets.
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Add it to Streamlit Secrets."
        )

    # CHANGED: Explicitly select v1beta.
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            api_version="v1beta"
        )
    )


# ==========================================
# 2. HANDLE SCHEMAS
# ==========================================

def get_schema(schema):

    if callable(schema):
        return schema()

    return schema


# ==========================================
# 3. COMMON GEMINI API CALL
# ==========================================

def call_gemini(
    client,
    contents,
    log,
    step,
    schema=None
):

    if client is None:
        raise ValueError("Gemini client is not configured.")

    start_time = time.time()

    try:

        request = {
            "model": MODEL,
            "input": contents,
            "timeout": 600
        }

        # CHANGED: Correct Interactions API JSON format.
        if schema is not None:

            request["response_format"] = {
                "type": "text",
                "mime_type": "application/json",
                "schema": get_schema(schema)
            }

        response = client.interactions.create(**request)

        result_text = response.output_text

        if not result_text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        elapsed = round(time.time() - start_time, 2)

        # CHANGED: Safely read available usage information.
        usage = getattr(response, "usage", None)

        input_tokens = getattr(
            usage, "input_tokens", 0
        ) or 0

        output_tokens = getattr(
            usage, "output_tokens", 0
        ) or 0

        log.append({
            "step": step,
            "seconds": elapsed,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens
        })

        if schema is not None:

            try:
                result = json.loads(result_text)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON returned for {step}."
                ) from error

            if not isinstance(result, dict):
                raise ValueError(
                    f"Invalid structured response for {step}."
                )

            return result

        return result_text.strip()

    except Exception as error:

        elapsed = round(time.time() - start_time, 2)

        log.append({
            "step": step,
            "seconds": elapsed,
            "input_tokens": 0,
            "output_tokens": 0,
            "error": str(error)
        })

        raise


# ==========================================
# 4. YOUTUBE VIDEO INPUT
# ==========================================

def video_part(url):

    # CHANGED: Correct Interactions API video input.
    return {
        "type": "video",
        "uri": url,
        "mime_type": "video/mp4"
    }


# ==========================================
# 5. TEST VIDEO
# ==========================================

def summarize_youtube_video(video_url):

    client = get_client()

    contents = [
        video_part(video_url),
        {
            "type": "text",
            "text": (
                "Summarize this public YouTube video "
                "in exactly three sentences."
            )
        }
    ]

    return call_gemini(
        client=client,
        contents=contents,
        log=[],
        step="video_test"
    )


# ==========================================
# 6. GENERATE NOTES
# ==========================================

def extract_notes(
    client,
    url,
    level,
    language,
    log
):

    text_prompt = NOTES_PROMPT(
        level,
        language
    )

    contents = [
        video_part(url),
        {
            "type": "text",
            "text": text_prompt
        }
    ]

    return call_gemini(
        client=client,
        contents=contents,
        log=log,
        step="notes",
        schema=NOTES_SCHEMA
    )


# ==========================================
# 7. GENERATE FLASHCARDS
# ==========================================

def make_flashcards(
    client,
    notes,
    count,
    language,
    log
):

    notes_text = json.dumps(
        notes,
        ensure_ascii=False
    )

    prompt_text = Flashcard_prompt(
        notes_text,
        count,
        language
    )

    result = call_gemini(
        client=client,
        contents=prompt_text,
        log=log,
        step="flashcards",
        schema=Flashcard_schema
    )

    cards = result.get("cards", [])

    if not isinstance(cards, list):
        raise ValueError("Invalid flashcard response.")

    return cards


# ==========================================
# 8. GENERATE QUIZ
# ==========================================

def make_quiz(
    client,
    notes,
    count,
    language,
    log
):

    notes_text = json.dumps(
        notes,
        ensure_ascii=False
    )

    prompt_text = Quiz_prompt(
        notes_text,
        count,
        language
    )

    result = call_gemini(
        client=client,
        contents=prompt_text,
        log=log,
        step="quiz",
        schema=Quiz_Schema
    )

    questions = result.get("questions", [])

    if not isinstance(questions, list):
        raise ValueError("Invalid quiz response.")

    return questions
