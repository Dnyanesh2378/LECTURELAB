
from gemini_client import summarize_youtube_video

VIDEO_URL = "https://youtu.be/pzBk5nraGbA?si=7DBO-Mko85aK_6pG"

try:
    result = summarize_youtube_video(VIDEO_URL)
    print("VIDEO TEST SUCCESSFUL")
    print(result)

except Exception as error:
    print("VIDEO TEST FAILED")
    print(type(error).__name__)
    print(error)
