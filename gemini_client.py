

import os
from dotenv import load_dotenv
from google import genai
from config import NOTES_SCHEMA, Flashcard_schema, Model, Quiz_prompt, prompt,Quiz_Schema
import time
import json
from config import NOTES_PROMPT
from config import Flashcard_prompt

def get_client():
    # Load environment variables
    load_dotenv()

    # Read API key
    key = os.getenv("GEMINI_API_KEY")

    # Check API key
    if not key:
        print("GEMINI_API_KEY not found in .env file.")
        return None

    # Create Gemini client
    client = genai.Client(api_key=key)

    return client


def summarize_youtube_video(video_url):
    client = get_client()

    if client is None:
        return None

    try:
        print("Gemini is processing your video...")

        interaction = client.interactions.create(
            model=Model,
            input=[
                {
                    "type": "text",
                    "text": "Please summarize the video in exactly 3 sentences."
                },
                {
                    "type": "video",
                    "uri": video_url
                }
            ]
        )

        return interaction.output_text

    except Exception as e:
        print(f"Error while processing video: {e}")
        return None


def video_part():
    Input = input("Enter the YouTube video URL: ")
    dict = {
        "type": "video",
        "uri": Input
    }
    return dict

def call_gemini(client,contents,log,step,schema):
    start_time = time.time()
    if schema:
        # interaction = client.interactions.create(
        #     model=Model,
        #     input=[
        #         {"type": "text", "text": contents},
        #         {"type": "json_schema", "schema": schema}
        #     ]
        # )
        interaction = client.interactions.create(
        model=Model,
        input=contents,
        response_format={
        "type": "text",
        "mime_type": "application/json",
        "schema": schema
        },
        )
    if not schema:
        interaction = client.interactions.create(
            model=Model,
            input=contents
        )
    log = {"step": "notes",
           "seconds": round(time.time() - start_time, 2),
           "input_tokens":interaction.usage.total_input_tokens,
           "output_tokens":interaction.usage.total_output_tokens
           }
    if schema ==1:
        return json.loads(interaction.output_text)
    else:
        return interaction.output_text



def extract_notes(client,url,level,language,log):
    # contents = [
    #     {"type": "text", "text": f"Please summarize the video in 3 sentences for a {level} audience in {language}."},
    #     {"type": "video", "uri": url}
    # ]
    # schema = NOTES_SCHEMA()
    # log = {}
    # step = "notes"
    # notes = call_gemini(client,contents,log,step,schema)
    # return notes
    NOTES_PROMPT()
    input = [ video_part(), {"type": "text", "text":prompt()}] 
    return call_gemini(client,input,log,"notes",NOTES_SCHEMA())


def make_flashcards(client,notes,count,language,log):
    notes = json.dumps(notes)
    Flashcard_prompt()
    result = call_gemini(client,prompt(notes,count,language),log=log,step="flashcards",schema=Flashcard_schema())     #check here once
    return result["cards"]


def make_quiz(client,notes,count,language,log):
    notes = json.dumps(notes)
    Quiz_prompt()
    result = call_gemini(client,prompt(notes,count,language),log=log,step="quiz",schema=Quiz_Schema())
    return result["questions"]
