# LectureLab

LectureLab is a Streamlit application that converts YouTube lectures into structured study materials using Google Gemini. It generates lecture notes, flashcards, and quizzes for English, Hindi, and Hinglish audiences.

**Repository:** https://github.com/Dnyanesh2378/lecturelab/tree/main

## Features

- 📹 Analyze public YouTube lecture videos
- 📝 Generate chapter-based lecture notes
- 🧠 Create customizable flashcards
- ✅ Build multiple-choice quizzes
- 🌐 Support English, Hindi, and Hinglish
- 🎓 Beginner, Intermediate, and Advanced levels
- 📊 Track API calls, tokens, and response time

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- python-dotenv
- Pandas

## Project Structure

```text
lecturelab/
├── app.py              # Streamlit application interface
├── config.py           # Prompts and response schemas
├── gemini_client.py    # Gemini API integration
├── helpers.py          # Validation and utility functions
├── requirements.txt    # Python dependencies
└── test_video.py       # Video-related testing