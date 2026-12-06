Model = "gemini-3.8-flash"
Languages = ["English","Hindi", "Hinglish"]
Levels= ["Beginner", "Intermediate", "Advanced"]

def prompt():
    prompt = """• Use both what is said and what is shown (slides, code, whiteboard),
                    • Split the video into chapters in time order, with the real start time as MM:SS or HH:MM:SS,
                    • Write 3–6 short key points per chapter,
                    • List key terms with a one-line definition,
                    • Write for a {level} audience in {language},
                    • Include only what is in the video"""

def NOTES_SCHEMA():
    notes={

    
    "title": "Python Lists",
    "summary": "Covers creating lists, indexing and slicing.",
    "chapters": [
    {"start": "00:00", "heading": "What is a list?", "key_points": ["...", "..."]}
    ],
    "key_terms": {
            "type": "array",
            "items": {
            "type": "object",
            "properties": {
            "term": {"type": "string"},
            "definition": {"type": "string"}
            },
            "required": ["term", "definition"]
            }
            }

    }


def NOTES_PROMPT():
    level = input("Enter the level of the audience (Beginner, Intermediate, Advanced): ")
    language = input("Enter the language of the audience(English/Hindi/Hinglish): ")
    prompt()


def Flashcard_schema():
    {"cards": [
{"front": "Are lists mutable?", "back": "Yes, they can be changed."}
]}


def Flashcard_prompt():
    count = input("Enter the number of flashcards you want to generate (5-20): ")
    language = input("Enter the language of the audience(English/Hindi/Hinglish): ")
    notes = input("Enter the notes from which to generate flashcards: ")
    prompt = { [ {"front": "It is a short question based on the notes", "back": "It is a 2-line answer in {language} , with a count of {count} from {notes}"}] }


def Quiz_Schema():
    {"questions": [
{
"question": "What does my_list[-1] return?",
"options": ["First item", "Last item", "An error", "Length"],
"correct_index": 1,
"explanation": "Negative indexes count from the end."
}
]}

def Quiz_prompt():
    count = input("Enter the number of quiz questions you want to generate (5-20): ")
    language = input("Enter the language of the audience(English/Hindi/Hinglish): ")
    notes = input("Enter the notes from which to generate quiz questions: ")
    prompt = { [ {"question": "It is a short question based on the notes", "options": ["Option 1", "Option 2", "Option 3", "Option 4"], "correct_index": 0, "explanation": "It is a short explanation of 1-2 lines in {language} , with a count of {count} from {notes}"}] }