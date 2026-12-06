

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


def get_client():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return None

    return genai.Client(api_key=api_key)

def call_gemini(client, contents, log, step, schema=None):
    if client is None:
        raise ValueError("Gemini client is not configured.")

    start_time = time.time()

    config = types.GenerateContentConfig(
        temperature=0.3,
        max_output_tokens=8192
    )

    if schema:
        config.response_mime_type = "application/json"
        config.response_schema = schema

    response = client.models.generate_content(
        model=MODEL,
        contents=contents,
        config=config
    )

    elapsed = round(time.time() - start_time, 2)
    usage = getattr(response, "usage_metadata", None)

    input_tokens = getattr(usage, "prompt_token_count", 0) or 0
    output_tokens = getattr(usage, "candidates_token_count", 0) or 0

    log.append({
        "step": step,
        "seconds": elapsed,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    })

    result_text = response.text

    if not result_text:
        raise ValueError("Gemini returned an empty response.")
    if schema:
        try:
            return json.loads(result_text)
        except json.JSONDecodeError as error:
            raise ValueError(
                "Gemini returned invalid JSON."
            ) from error

    return result_text


def summarize_youtube_video(video_url):
    client = get_client()

    if client is None:
        raise ValueError(
            "GEMINI_API_KEY not found. Add it to your .env file."
        )

    contents = types.Content(
        parts=[
            types.Part(
                file_data=types.FileData(file_uri=video_url)
            ),
            types.Part(
                text="Summarize this public YouTube video in exactly 3 sentences."
            )
        ]
    )

    return call_gemini(
        client=client,
        contents=contents,
        log=[],
        step="video_test"
    )

def video_part(url):
    return types.Part(
        file_data=types.FileData(file_uri=url)
    )



def extract_notes(client, url, level, language, log):
    contents = types.Content(
        parts=[
            video_part(url),
            types.Part(
                text=NOTES_PROMPT(level, language)
            )
        ]
    )

    return call_gemini(
        client=client,
        contents=contents,
        log=log,
        step="notes",
        schema=NOTES_SCHEMA()
    )
def make_flashcards(client, notes, count, language, log):
    notes_text = json.dumps(notes, ensure_ascii=False)

    result = call_gemini(
        client=client,
        contents=Flashcard_prompt(
            notes_text,
            count,
            language
        ),
        log=log,
        step="flashcards",
        schema=Flashcard_schema()
    )

    return result.get("cards", [])


def make_quiz(client, notes, count, language, log):
    notes_text = json.dumps(notes, ensure_ascii=False)

    result = call_gemini(
        client=client,
        contents=Quiz_prompt(
            notes_text,
            count,
            language
        ),
        log=log,
        step="quiz",
        schema=Quiz_Schema()
    )

    return result.get("questions", [])

