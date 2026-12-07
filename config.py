MODEL = "gemini-3.8-flash"
LANGUAGES = ["English","Hindi", "Hinglish"]
LEVELS= ["Beginner", "Intermediate", "Advanced"]

def prompt(LEVELS="Beginner",LANGUAGES="English"):  
    prompt = f"""
You are an expert lecture note maker.

Create structured study notes from the YouTube lecture.

Instructions:
- Use information spoken in the video and visible on screen.
- Divide the lecture into chapters in time order.
- Include the real chapter start time in MM:SS or HH:MM:SS format.
- Write 3-6 short key points per chapter.
- Include important terms with one-line definitions.
- Write for a {LEVELS} audience.
- Use {LANGUAGES}.
- Do not invent information that is not present in the video.

Return valid JSON matching the requested schema.
"""
    return prompt

def NOTES_SCHEMA():
    return {
        "type": "OBJECT",
        "properties": {
            "title": {"type": "STRING"},
            "summary": {"type": "STRING"},
            "chapters": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "start": {"type": "STRING"},
                        "heading": {"type": "STRING"},
                        "key_points": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"}
                        }
                    },
                    "required": ["start", "heading", "key_points"]
                }
            },
            "key_terms": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "term": {"type": "STRING"},
                        "definition": {"type": "STRING"}
                    },
                    "required": ["term", "definition"]
                }
            }
        },
        "required": ["title", "summary", "chapters", "key_terms"]
    }



    
    

def NOTES_PROMPT(LEVELS,LANGUAGES):
    return prompt(LEVELS, LANGUAGES)



def Flashcard_schema():
    return {
        "type": "OBJECT",
        "properties": {
            "cards": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "front": {"type": "STRING"},
                        "back": {"type": "STRING"}
                    },
                    "required": ["front", "back"]
                }
            }
        },
        "required": ["cards"]
    }

def Flashcard_prompt(notes,count,LANGUAGES):
    return f"""
Create exactly {count} useful flashcards from these lecture notes.

Language: {LANGUAGES}

Rules:
- Front: one short question.
- Back: a clear answer in 1-3 sentences.
- Cover important concepts, definitions, and examples.
- Do not repeat questions.
- Do not add information that is not in the notes.

Lecture notes:
{notes}
"""

def Quiz_Schema():
    return {
        "type": "OBJECT",
        "properties": {
            "questions": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question": {"type": "STRING"},
                        "options": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"}
                        },
                        "correct_index": {"type": "INTEGER"},
                        "explanation": {"type": "STRING"}
                    },
                    "required": [
                        "question",
                        "options",
                        "correct_index",
                        "explanation"
                    ]
                }
            }
        },
        "required": ["questions"]
    }
def Quiz_prompt(notes,count,LANGUAGES):
    return f"""
Create exactly {count} multiple-choice questions from these lecture notes.

Language: {LANGUAGES}

Rules:
- Each question must have exactly 4 different options.
- Only one option must be correct.
- correct_index must be 0, 1, 2, or 3.
- Include a short explanation for the correct answer.
- Avoid repeated questions.
- Do not use information outside the notes.

Lecture notes:
{notes}
"""