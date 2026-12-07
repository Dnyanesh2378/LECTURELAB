
# ==========================================
# LECTURELAB CONFIGURATION
# ==========================================

# CHANGED: Keep the model name in one place.
MODEL = "gemini-3.8-flash"

LANGUAGES = ["English", "Hindi", "Hinglish"]

LEVELS = ["Beginner", "Intermediate", "Advanced"]


# ==========================================
# NOTES PROMPT
# ==========================================

# CHANGED: Use level and language as parameters.
def prompt(level="Beginner", language="English"):

    return f"""
You are an expert lecture note maker.

Create structured study notes from the YouTube lecture.

Instructions:
- Use information spoken in the video and visible on screen.
- Divide the lecture into chapters in time order.
- Include real chapter start times in MM:SS or HH:MM:SS format.
- Write 3-6 short key points per chapter.
- Include important terms with one-line definitions.
- Write for a {level} audience.
- Use {language}.
- Do not invent information that is not present in the video.
- Make the notes clear, accurate and useful for revision.

Return valid JSON matching the requested schema.
"""


# Keep this function for compatibility with gemini_client.py.
def NOTES_PROMPT(level="Beginner", language="English"):
    return prompt(level, language)


# ==========================================
# NOTES JSON SCHEMA
# ==========================================

def NOTES_SCHEMA():

    return {
        "type": "OBJECT",
        "properties": {
            "title": {
                "type": "STRING"
            },
            "summary": {
                "type": "STRING"
            },
            "chapters": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "start": {
                            "type": "STRING"
                        },
                        "heading": {
                            "type": "STRING"
                        },
                        "key_points": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            }
                        }
                    },
                    "required": [
                        "start",
                        "heading",
                        "key_points"
                    ]
                }
            },
            "key_terms": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "term": {
                            "type": "STRING"
                        },
                        "definition": {
                            "type": "STRING"
                        }
                    },
                    "required": [
                        "term",
                        "definition"
                    ]
                }
            }
        },
        "required": [
            "title",
            "summary",
            "chapters",
            "key_terms"
        ]
    }


# ==========================================
# FLASHCARD JSON SCHEMA
# ==========================================

def Flashcard_schema():

    return {
        "type": "OBJECT",
        "properties": {
            "cards": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "front": {
                            "type": "STRING"
                        },
                        "back": {
                            "type": "STRING"
                        }
                    },
                    "required": [
                        "front",
                        "back"
                    ]
                }
            }
        },
        "required": ["cards"]
    }


# ==========================================
# FLASHCARD PROMPT
# ==========================================

# CHANGED: Consistent parameter names.
def Flashcard_prompt(notes, count, language):

    return f"""
You are an expert educational flashcard creator.

Create exactly {count} useful flashcards from these lecture notes.

Language: {language}

Rules:
- Front: one short question.
- Back: a clear answer in 1-3 sentences.
- Cover important concepts, definitions and examples.
- Do not repeat questions.
- Do not add information that is not in the notes.
- Keep the cards suitable for revision.

Lecture notes:
{notes}
"""


# ==========================================
# QUIZ JSON SCHEMA
# ==========================================

def Quiz_Schema():

    return {
        "type": "OBJECT",
        "properties": {
            "questions": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question": {
                            "type": "STRING"
                        },
                        "options": {
                            "type": "ARRAY",
                            "items": {
                                "type": "STRING"
                            },
                            # CHANGED: Exactly four options.
                            "minItems": 4,
                            "maxItems": 4
                        },
                        "correct_index": {
                            "type": "INTEGER",
                            # CHANGED: Valid answer index only.
                            "minimum": 0,
                            "maximum": 3
                        },
                        "explanation": {
                            "type": "STRING"
                        }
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


# ==========================================
# QUIZ PROMPT
# ==========================================

# CHANGED: Consistent parameter names.
def Quiz_prompt(notes, count, language):

    return f"""
You are an expert quiz creator.

Create exactly {count} multiple-choice questions
from these lecture notes.

Language: {language}

Rules:
- Each question must have exactly 4 different options.
- Only one option must be correct.
- correct_index must be 0, 1, 2, or 3.
- Include a short explanation for the correct answer.
- Avoid repeated questions.
- Do not use information outside the notes.
- Make questions appropriate for revision.

Lecture notes:
{notes}
"""
